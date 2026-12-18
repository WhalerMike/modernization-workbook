#Requires -Version 7.1
<#
    CyberHygiene: build the quarterly Cyber Hygiene attestation that BOD 26-04, required action 4.2 asks
    for (publicly exposed IP addresses and agency-owned domain names, with the additions and removals
    since the previous quarter), check it against CISA's attested scope, and record it as hashed, chained
    evidence. Read-only: nothing here connects to a network, a tenant or CISA. It reads CSV files the
    agency fills, optionally the Azure security kit's exposure register, and the kit's config files.
    Book 12, Chapter 06 ("CISA's scan from outside: Cyber Hygiene") is the procedure this follows.
#>

$script:KitRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$script:ConfigRoot = Join-Path $script:KitRoot 'config'
$script:Utf8 = [Text.UTF8Encoding]::new($false)

#region Files and hashes

function Read-CyhJson {
    <#
    .SYNOPSIS
        Reads a JSON file as ordered hashtables, keeping date-like strings as the text in the file.
    .EXAMPLE
        Read-CyhJson -Path config/rules.json
    #>
    param([Parameter(Mandatory)][string]$Path)
    Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json -AsHashtable -DateKind String
}
function Write-CyhJson {
    <#
    .SYNOPSIS
        Writes a value as indented JSON, UTF-8 without a byte order mark, LF line endings.
    .EXAMPLE
        Write-CyhJson -Path out/x.json -Value @{ a = 1 }
    #>
    param([Parameter(Mandatory)][string]$Path, [Parameter(Mandatory)][AllowEmptyCollection()]$Value)
    # .NET resolves a relative path against the process folder, not the PowerShell location: resolve it here
    $Path = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    $dir = Split-Path -Parent $Path
    if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    $json = (ConvertTo-Json -InputObject $Value -Depth 32) -replace "`r`n", "`n"
    [IO.File]::WriteAllText($Path, $json + "`n", $script:Utf8)
}
function Write-CyhText {
    param([Parameter(Mandatory)][string]$Path, [Parameter(Mandatory)][AllowEmptyString()][string]$Text)
    $Path = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Path)
    $dir = Split-Path -Parent $Path
    if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    [IO.File]::WriteAllText($Path, ($Text -replace "`r`n", "`n"), $script:Utf8)
}
function ConvertTo-CyhCsvText {
    <#
    .SYNOPSIS
        Rows as CSV text with the columns in the order given, every value quoted, LF line endings.
    #>
    param([AllowEmptyCollection()][object[]]$Rows = @(), [Parameter(Mandatory)][string[]]$Columns)
    $q = { param($v) '"' + ("$v" -replace '"', '""') + '"' }
    $lines = [Collections.Generic.List[string]]::new()
    $lines.Add((($Columns | ForEach-Object { & $q $_ }) -join ','))
    foreach ($r in $Rows) { $lines.Add((($Columns | ForEach-Object { & $q $r.$_ }) -join ',')) }
    ($lines -join "`n") + "`n"
}
function Get-CyhFileHash {
    <#
    .SYNOPSIS
        Returns a file's SHA-256 as lowercase hex.
    .EXAMPLE
        Get-CyhFileHash -Path tests/fixtures/q4/network.csv
    #>
    param([Parameter(Mandatory)][string]$Path)
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}
function ConvertTo-CyhUtc {
    <#
    .SYNOPSIS
        Returns a date and time as UTC text, yyyy-MM-ddTHH:mm:ssZ.
    .EXAMPLE
        ConvertTo-CyhUtc '2026-12-18T10:00:00-05:00'     # 2026-12-18T15:00:00Z
    #>
    param([Parameter(Mandatory)][string]$Value)
    ([DateTimeOffset]::Parse($Value, [Globalization.CultureInfo]::InvariantCulture)).UtcDateTime.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'")
}
function Write-CyhManifest {
    param([Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][System.Collections.IDictionary]$Info)
    $files = [ordered]@{}
    $root = (Resolve-Path -LiteralPath $OutputPath).Path
    foreach ($f in (Get-ChildItem -LiteralPath $OutputPath -Recurse -File | Where-Object Name -NE 'manifest.json' | Sort-Object FullName)) {
        $files[[IO.Path]::GetRelativePath($root, $f.FullName).Replace('\', '/')] = Get-CyhFileHash -Path $f.FullName
    }
    $m = [ordered]@{ schema = 'fmp-cyh-manifest/1' }
    foreach ($k in $Info.Keys) { $m[$k] = $Info[$k] }
    $m.files = $files
    Write-CyhJson -Path (Join-Path $OutputPath 'manifest.json') -Value $m
    $m
}
function Get-CyhConfig {
    <#
    .SYNOPSIS
        Reads one of the kit's config files: rules or requirements.
    .EXAMPLE
        (Get-CyhConfig -Name rules).rules['CYH-01'].severity
    #>
    param([Parameter(Mandatory)][ValidateSet('rules', 'requirements')][string]$Name)
    Read-CyhJson -Path (Join-Path $script:ConfigRoot "$Name.json")
}

#endregion

#region Addresses and names

# Not publicly exposed: private, shared, loopback, link-local, multicast and other special-purpose space
# (RFC 1918, RFC 6598, RFC 3927, RFC 4193, RFC 4291). Documentation ranges are left out on purpose: the
# kit's fictional fixtures use them.
$script:NotPublic = @('0.0.0.0/8', '10.0.0.0/8', '100.64.0.0/10', '127.0.0.0/8', '169.254.0.0/16', '172.16.0.0/12',
    '192.168.0.0/16', '224.0.0.0/4', '240.0.0.0/4', '::/128', '::1/128', 'fc00::/7', 'fe80::/10', 'ff00::/8')

function ConvertTo-CyhNetwork {
    <#
    .SYNOPSIS
        Parses an IPv4 or IPv6 address, or a CIDR range, into its family, network bytes, prefix length and
        canonical text (a single address has no /prefix). Returns $null for anything else, and for a
        range whose address has host bits set.
    .EXAMPLE
        ConvertTo-CyhNetwork '2001:DB8:0:0::/48'      # canonical 2001:db8::/48
    #>
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Value)
    $v = $Value.Trim()
    if ($v -notmatch '^([0-9A-Fa-f:.]+)(/(\d{1,3}))?$') { return $null }
    $text = $Matches[1]; $len = $Matches[3]
    $addr = $null
    if (-not [Net.IPAddress]::TryParse($text, [ref]$addr)) { return $null }
    # TryParse reads "10" or "10.1" as IPv4: only a dotted quad counts here
    if ($addr.AddressFamily -eq 'InterNetwork' -and $text -notmatch '^\d{1,3}(\.\d{1,3}){3}$') { return $null }
    $bytes = $addr.GetAddressBytes()
    $max = $bytes.Length * 8
    $prefix = if ($len) { [int]$len } else { $max }
    if ($prefix -gt $max) { return $null }
    for ($i = 0; $i -lt $max; $i++) {
        if ($i -ge $prefix -and ($bytes[[math]::Floor($i / 8)] -band (0x80 -shr ($i % 8)))) { return $null }
    }
    $text = $addr.ToString().ToLowerInvariant()
    [pscustomobject]@{
        Family = $(if ($bytes.Length -eq 4) { 'IPv4' } else { 'IPv6' }); Bytes = $bytes; Prefix = $prefix
        Canonical = $(if ($prefix -eq $max) { $text } else { "$text/$prefix" })
    }
}
function Test-CyhNetworkContains {
    <#
    .SYNOPSIS
        True when network $Outer contains network $Inner (same family, shorter or equal prefix, same leading bits).
    .EXAMPLE
        Test-CyhNetworkContains -Outer (ConvertTo-CyhNetwork '192.0.2.0/28') -Inner (ConvertTo-CyhNetwork '192.0.2.9')
    #>
    param([Parameter(Mandatory)]$Outer, [Parameter(Mandatory)]$Inner)
    if ($Outer.Family -ne $Inner.Family -or $Outer.Prefix -gt $Inner.Prefix) { return $false }
    for ($i = 0; $i -lt $Outer.Prefix; $i++) {
        $m = 0x80 -shr ($i % 8); $b = [math]::Floor($i / 8)
        if (($Outer.Bytes[$b] -band $m) -ne ($Inner.Bytes[$b] -band $m)) { return $false }
    }
    $true
}
function Test-CyhPublic {
    <#
    .SYNOPSIS
        True unless the network overlaps private, shared or special-purpose space.
    .EXAMPLE
        Test-CyhPublic (ConvertTo-CyhNetwork '10.20.0.5')     # False
    #>
    param([Parameter(Mandatory)]$Network)
    foreach ($r in $script:NotPublic) {
        $n = ConvertTo-CyhNetwork $r
        if ((Test-CyhNetworkContains -Outer $n -Inner $Network) -or (Test-CyhNetworkContains -Outer $Network -Inner $n)) { return $false }
    }
    $true
}
function ConvertTo-CyhName {
    <#
    .SYNOPSIS
        Lowercases a domain or host name and drops a trailing dot. Returns $null if it isn't a valid name.
    .EXAMPLE
        ConvertTo-CyhName 'Portal.Contoso.Example.'     # portal.contoso.example
    #>
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Value)
    $v = $Value.Trim().TrimEnd('.').ToLowerInvariant()
    if ($v.Length -gt 253 -or $v -notmatch '^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{0,61}[a-z0-9]$') { return $null }
    $v
}

#endregion

#region Reading the sources

function Read-CyhCsv {
    param([Parameter(Mandatory)][string]$Path)
    $rows = @(Import-Csv -LiteralPath $Path)
    # A filled template still carries its placeholder row only if someone forgot it: drop rows of <placeholders>
    @($rows | Where-Object { -not ("$($_.value)" -match '^<.*>$') })
}
function Import-CyhSources {
    <#
    .SYNOPSIS
        Reads every source CSV (the exposed-scope template's columns) in a folder or the files given, and,
        with -AzureRegisterPath, the Azure security kit's exposure register (register.json): public IPs as
        ip rows, Front Door and application gateway host names as hostname rows (Front Door is a
        provider-shared front end). Returns one object per row with the file it came from.
    .EXAMPLE
        Import-CyhSources -SourcePath tests/fixtures/q4 -AzureRegisterPath tests/fixtures/q4/azure/register.json
    #>
    param([Parameter(Mandatory)][string[]]$SourcePath, [string]$AzureRegisterPath)
    $files = foreach ($p in $SourcePath) {
        if (Test-Path -LiteralPath $p -PathType Container) { Get-ChildItem -LiteralPath $p -Filter '*.csv' -File | Sort-Object Name }
        elseif (Test-Path -LiteralPath $p) { Get-Item -LiteralPath $p }
        else { throw "Source not found: $p" }
    }
    $out = [Collections.Generic.List[object]]::new()
    foreach ($f in $files) {
        $rows = Read-CyhCsv -Path $f.FullName
        foreach ($col in 'type', 'value', 'owner', 'source', 'hosting') {
            if ($rows.Count -and -not ($rows[0].PSObject.Properties.Name -contains $col)) { throw "$($f.Name) has no '$col' column: use templates/exposed-scope.template.csv." }
        }
        foreach ($r in $rows) {
            $out.Add([pscustomobject]@{ type = "$($r.type)".Trim().ToLowerInvariant(); value = "$($r.value)".Trim(); owner = "$($r.owner)".Trim()
                    source = "$($r.source)".Trim(); hosting = $(if ("$($r.hosting)".Trim()) { "$($r.hosting)".Trim().ToLowerInvariant() } else { 'agency' })
                    system = "$($r.system)".Trim(); notes = "$($r.notes)".Trim(); file = $f.Name })
        }
    }
    if ($AzureRegisterPath) {
        foreach ($e in @(Read-CyhJson -Path $AzureRegisterPath)) {
            $base = @{ owner = "$($e.owner)".Trim(); source = 'azure-register'; system = "$($e.name)"; notes = "$($e.type)"; file = (Split-Path -Leaf $AzureRegisterPath) }
            if ("$($e.type)" -eq 'PublicIP') {
                foreach ($ip in [regex]::Matches("$($e.publicName)", '[0-9]{1,3}(\.[0-9]{1,3}){3}|[0-9a-fA-F]*:[0-9a-fA-F:]+')) {
                    $out.Add([pscustomobject]($base + @{ type = 'ip'; value = $ip.Value; hosting = 'agency' }))
                }
            }
            elseif ("$($e.type)" -match '^(FrontDoor|ApplicationGateway)' -and (ConvertTo-CyhName "$($e.publicName)")) {
                $out.Add([pscustomobject]($base + @{ type = 'hostname'; value = "$($e.publicName)"; hosting = $(if ("$($e.type)" -like 'FrontDoor*') { 'provider-shared' } else { 'agency' }) }))
            }
        }
    }
    $out.ToArray()
}

#endregion

#region The attestation

function New-CyhFinding {
    param([Parameter(Mandatory)][string]$Rule, [string]$Type = '', [string]$Value = '', [string]$Owner = '', [Parameter(Mandatory)][string]$Detail,
        [System.Collections.IDictionary]$Rules = (Get-CyhConfig -Name rules))
    [pscustomobject][ordered]@{ rule = $Rule; severity = $Rules.rules[$Rule].severity; title = $Rules.rules[$Rule].title; type = $Type; value = $Value; owner = $Owner; detail = $Detail }
}
function Invoke-CyhAttestation {
    <#
    .SYNOPSIS
        Builds one quarter's Cyber Hygiene attestation from the source CSVs (and the Azure register, if
        given): attestation.csv (the publicly exposed addresses and agency-owned domains to send),
        changes.csv (additions and removals since -PreviousPath), findings.csv/json, summary.md (the cover
        note the CISO approves) and manifest.json. With -CisaScopePath, compares the list with the scope
        listed in the weekly report's Attachment section. Writes nothing outside -OutputPath and sends
        nothing: the approved list goes to CISA through the scope change process.
    .EXAMPLE
        Invoke-CyhAttestation -SourcePath tests/fixtures/q4 -Quarter 2026-Q4 -OutputPath out/q4 -PreviousPath out/q3/attestation.csv
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string[]]$SourcePath,
        [Parameter(Mandatory)][ValidatePattern('^\d{4}-Q[1-4]$')][string]$Quarter,
        [Parameter(Mandatory)][string]$OutputPath,
        [string]$AzureRegisterPath,
        [string]$PreviousPath,
        [string]$CisaScopePath,
        [string]$ChangeReasonsPath,
        [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
    )
    $AsOf = ConvertTo-CyhUtc $AsOf
    $rules = Get-CyhConfig -Name rules
    $find = [Collections.Generic.List[object]]::new()
    $f = { param($rule, $type, $value, $owner, $detail) $find.Add((New-CyhFinding -Rule $rule -Type $type -Value $value -Owner $owner -Detail $detail -Rules $rules)) }
    $rows = Import-CyhSources -SourcePath $SourcePath -AzureRegisterPath $AzureRegisterPath

    # 1. Parse and merge: one entry per type and canonical value
    $merged = [ordered]@{}
    foreach ($r in $rows) {
        $canon = $null; $net = $null
        switch ($r.type) {
            'ip' { $net = ConvertTo-CyhNetwork $r.value; if ($net) { $canon = $net.Canonical } }
            { $_ -in 'domain', 'hostname' } { $canon = ConvertTo-CyhName $r.value }
            default { }
        }
        if (-not $canon) { & $f 'CYH-02' $r.type $r.value $r.owner "$($r.file): '$($r.value)' isn't a valid $(if ($r.type -in 'ip','domain','hostname') { $r.type } else { "value (type '$($r.type)' isn't ip, domain or hostname)" })"; continue }
        $key = "$($r.type)|$canon"
        if (-not $merged.Contains($key)) {
            $merged[$key] = [pscustomobject]@{ type = $r.type; value = $canon; network = $net; owners = [Collections.Generic.List[string]]::new()
                sources = [Collections.Generic.List[string]]::new(); hosting = [Collections.Generic.List[string]]::new(); systems = [Collections.Generic.List[string]]::new() }
        }
        $m = $merged[$key]
        if ($r.owner -and -not $m.owners.Contains($r.owner)) { $m.owners.Add($r.owner) }
        $src = $(if ($r.source) { $r.source } else { $r.file })
        if (-not $m.sources.Contains($src)) { $m.sources.Add($src) }
        if (-not $m.hosting.Contains($r.hosting)) { $m.hosting.Add($r.hosting) }
        if ($r.system -and -not $m.systems.Contains($r.system)) { $m.systems.Add($r.system) }
    }

    # 2. Check each entry and decide what goes in the list
    $list = [Collections.Generic.List[object]]::new()
    $excluded = [Collections.Generic.List[object]]::new()
    foreach ($m in $merged.Values) {
        $owner = $m.owners -join '; '
        if (-not $m.owners.Count) { & $f 'CYH-01' $m.type $m.value '' "from $($m.sources -join ', '): name the team that answers for it" }
        if ($m.owners.Count -gt 1) { & $f 'CYH-03' $m.type $m.value $owner "sources $($m.sources -join ', ') disagree: settle one owner" }
        $hosting = if ($m.hosting.Contains('third-party')) { 'third-party' } elseif ($m.hosting.Contains('agency')) { 'agency' } else { 'provider-shared' }
        if ($m.type -eq 'ip') {
            if (-not (Test-CyhPublic $m.network)) { & $f 'CYH-04' 'ip' $m.value $owner 'private, shared or reserved space: correct the source, or remove the row'; $excluded.Add($m); continue }
            if ($hosting -eq 'provider-shared') { & $f 'CYH-05' 'ip' $m.value $owner "left out of the list ($($m.sources -join ', ')); the agency domain that points at it is attested"; $excluded.Add($m); continue }
        }
        if ($m.type -eq 'hostname') { continue }
        if ($hosting -eq 'third-party') { & $f 'CYH-10' $m.type $m.value $owner "hosted by a third party$(if ($m.systems.Count) { " ($($m.systems -join ', '))" }): confirm in its contract that the provider reports vulnerability status to the agency" }
        $list.Add([pscustomobject][ordered]@{ type = $m.type; value = $m.value; owner = $owner; hosting = $hosting; systems = ($m.systems -join '; '); sources = ($m.sources -join '; '); network = $m.network })
    }
    $domains = @($list | Where-Object type -EQ 'domain' | ForEach-Object value)
    foreach ($h in @($merged.Values | Where-Object type -EQ 'hostname')) {
        $under = @($domains | Where-Object { $h.value -eq $_ -or $h.value.EndsWith(".$_") })
        if (-not $under.Count) { & $f 'CYH-06' 'hostname' $h.value ($h.owners -join '; ') "no agency-owned domain in the list covers it ($($h.sources -join ', ')): add its registered domain, or explain who owns it" }
    }

    # 3. Additions and removals since the previous quarter
    $changes = [Collections.Generic.List[object]]::new()
    if ($PreviousPath) {
        $prev = @{}; foreach ($p in (Read-CyhCsv -Path $PreviousPath)) { $prev["$($p.type)|$($p.value)"] = $p }
        $now = @{}; foreach ($l in $list) { $now["$($l.type)|$($l.value)"] = $l }
        $reasons = @{}
        if ($ChangeReasonsPath) { foreach ($c in (Read-CyhCsv -Path $ChangeReasonsPath)) { $k = "$($c.type)".Trim().ToLowerInvariant(); $v = if ($k -eq 'ip') { (ConvertTo-CyhNetwork "$($c.value)").Canonical } else { ConvertTo-CyhName "$($c.value)" }; if ($v) { $reasons["$k|$v"] = $c } } }
        foreach ($k in ($now.Keys | Where-Object { -not $prev.ContainsKey($_) } | Sort-Object)) { $changes.Add([pscustomobject][ordered]@{ change = 'Added'; type = $now[$k].type; value = $now[$k].value; owner = $now[$k].owner; reason = "$($reasons[$k].reason)"; changeTicket = "$($reasons[$k].change)"; approvedOn = "$($reasons[$k].approvedOn)" }) }
        foreach ($k in ($prev.Keys | Where-Object { -not $now.ContainsKey($_) } | Sort-Object)) { $changes.Add([pscustomobject][ordered]@{ change = 'Removed'; type = $prev[$k].type; value = $prev[$k].value; owner = $prev[$k].owner; reason = "$($reasons[$k].reason)"; changeTicket = "$($reasons[$k].change)"; approvedOn = "$($reasons[$k].approvedOn)" }) }
        foreach ($c in @($changes | Where-Object { -not $_.reason })) { & $f 'CYH-09' $c.type $c.value $c.owner "$($c.change) since the previous quarter with no reason in the change-reasons file" }
    }

    # 4. Compare with CISA's attested scope
    $scopeCount = $null
    if ($CisaScopePath) {
        $scope = @(foreach ($s in (Read-CyhCsv -Path $CisaScopePath)) {
                $v = "$($s.value)".Trim(); if (-not $v) { continue }
                $n = ConvertTo-CyhNetwork $v
                if ($n) { [pscustomobject]@{ type = 'ip'; value = $n.Canonical; network = $n } }
                elseif ($nm = ConvertTo-CyhName $v) { [pscustomobject]@{ type = 'domain'; value = $nm; network = $null } }
                else { & $f 'CYH-02' '' $v '' "$(Split-Path -Leaf $CisaScopePath): '$v' isn't an address, range or domain" }
            })
        $scopeCount = $scope.Count
        $covers = { param($a, $b) if ($a.type -ne $b.type) { return $false }; if ($a.type -eq 'ip') { Test-CyhNetworkContains -Outer $a.network -Inner $b.network } else { $a.value -eq $b.value } }
        foreach ($s in $scope) {
            # A removal recorded with its reason is already in changes.csv: this update takes it out of the scope
            if (@($changes | Where-Object { $_.change -eq 'Removed' -and $_.reason -and $_.type -eq $s.type -and $_.value -eq $s.value }).Count) { continue }
            if (-not @($list | Where-Object { (& $covers $_ $s) -or (& $covers $s $_) }).Count) { & $f 'CYH-07' $s.type $s.value '' 'CISA scans it today: record it as removed with a reason, or find the source that is missing it' }
        }
        # The weekly report's attachment may list addresses only: compare domains only when it lists some
        $scopeHasDomains = [bool]@($scope | Where-Object type -EQ 'domain').Count
        foreach ($l in @($list | Where-Object { $_.type -eq 'ip' -or $scopeHasDomains })) {
            if (-not @($scope | Where-Object { & $covers $_ $l }).Count) { & $f 'CYH-08' $l.type $l.value $l.owner 'not scanned today: this update adds it to the scope' }
        }
    }

    # 5. Write the outputs
    if (Test-Path -LiteralPath $OutputPath) { Remove-Item -Recurse -Force -LiteralPath $OutputPath }
    New-Item -ItemType Directory -Force -Path $OutputPath | Out-Null
    $sorted = @($list | Sort-Object @{ e = { if ($_.type -eq 'ip') { 0 } else { 1 } } }, @{ e = { if ($_.network) { $_.network.Family } else { '' } } }, @{ e = { if ($_.network) { ($_.network.Bytes | ForEach-Object { '{0:x2}' -f $_ }) -join '' } else { $_.value } } }, value)
    Write-CyhText -Path (Join-Path $OutputPath 'attestation.csv') -Text (ConvertTo-CyhCsvText -Rows $sorted -Columns type, value, owner, hosting, systems, sources)
    Write-CyhText -Path (Join-Path $OutputPath 'changes.csv') -Text (ConvertTo-CyhCsvText -Rows @($changes) -Columns change, type, value, owner, reason, changeTicket, approvedOn)
    $order = @{ Fail = 0; Warn = 1; Info = 2 }
    $fs = @($find | Sort-Object @{ e = { $order[$_.severity] } }, rule, value)
    Write-CyhJson -Path (Join-Path $OutputPath 'findings.json') -Value @($fs)
    Write-CyhText -Path (Join-Path $OutputPath 'findings.csv') -Text (ConvertTo-CyhCsvText -Rows $fs -Columns rule, severity, type, value, owner, detail)
    $counts = [ordered]@{
        sourceRows = @($rows).Count; addresses = @($sorted | Where-Object type -EQ 'ip').Count; domains = @($sorted | Where-Object type -EQ 'domain').Count
        hostnamesChecked = @($merged.Values | Where-Object type -EQ 'hostname').Count; excluded = $excluded.Count
        added = @($changes | Where-Object change -EQ 'Added').Count; removed = @($changes | Where-Object change -EQ 'Removed').Count
        fail = @($fs | Where-Object severity -EQ 'Fail').Count; warn = @($fs | Where-Object severity -EQ 'Warn').Count; info = @($fs | Where-Object severity -EQ 'Info').Count
    }
    $result = if ($counts.fail) { 'Fail' } else { 'Pass' }
    $md = [Collections.Generic.List[string]]::new()
    $md.Add("# Cyber Hygiene scope attestation, $Quarter"); $md.Add('')
    $md.Add('> **Keep this folder inside the boundary.** Together, these files are a map of the agency''s internet-facing attack surface.'); $md.Add('')
    $md.Add("Built $AsOf from $($counts.sourceRows) source rows$(if ($AzureRegisterPath) { ', the Azure exposure register included' }). BOD 26-04, required action 4.2 asks for this update once a quarter, or when CISA asks, through the Cyber Hygiene scope change process.")
    $md.Add(''); $md.Add('| | Count |'); $md.Add('|---|---|')
    $md.Add("| Publicly exposed addresses and ranges | $($counts.addresses) |"); $md.Add("| Agency-owned domains | $($counts.domains) |")
    $md.Add("| Host names checked against the domains | $($counts.hostnamesChecked) |"); $md.Add("| Left out (provider-shared or not public) | $($counts.excluded) |")
    if ($PreviousPath) { $md.Add("| Added since the previous quarter | $($counts.added) |"); $md.Add("| Removed since the previous quarter | $($counts.removed) |") }
    if ($null -ne $scopeCount) { $md.Add("| Entries in CISA's attested scope | $scopeCount |") }
    $md.Add("| Findings: Fail, Warn, Info | $($counts.fail), $($counts.warn), $($counts.info) |"); $md.Add('')
    if ($counts.fail) { $md.Add("**Not ready to approve:** fix the $($counts.fail) Fail finding(s) in ``findings.csv`` and run the kit again.") }
    else { $md.Add('**Ready for the CISO''s review.** Explain each Warn finding below before approving.') }
    foreach ($s in 'Fail', 'Warn') {
        $g = @($fs | Where-Object severity -EQ $s); if (-not $g.Count) { continue }
        $md.Add(''); $md.Add("## $s"); $md.Add('')
        foreach ($x in $g) { $md.Add("- **$($x.rule)** $($x.value): $($x.detail)") }
    }
    $md.Add(''); $md.Add('## Approval'); $md.Add('')
    $md.Add('The kit checks the list; a person decides it is complete and correct. Record the approval here, send `attestation.csv` and `changes.csv` to CISA through the scope change process (get the current steps from vulnerability@cisa.dhs.gov), and file CISA''s acknowledgment with this folder.'); $md.Add('')
    $md.Add('- Approved by (name and role): <name>, <CISO or designee>'); $md.Add('- Approved on: <yyyy-mm-dd>'); $md.Add('- Sent to CISA on: <yyyy-mm-dd>'); $md.Add('- CISA acknowledgment: <reference or date>')
    Write-CyhText -Path (Join-Path $OutputPath 'summary.md') -Text (($md -join "`n") + "`n")
    $inputs = [ordered]@{}
    foreach ($p in $SourcePath) { foreach ($x in @(if (Test-Path -LiteralPath $p -PathType Container) { Get-ChildItem -LiteralPath $p -Filter '*.csv' -File } else { Get-Item -LiteralPath $p })) { $inputs[$x.Name] = Get-CyhFileHash -Path $x.FullName } }
    foreach ($p in @($AzureRegisterPath, $PreviousPath, $CisaScopePath, $ChangeReasonsPath) | Where-Object { $_ }) { $inputs[(Split-Path -Leaf $p)] = Get-CyhFileHash -Path $p }
    $null = Write-CyhManifest -OutputPath $OutputPath -Info ([ordered]@{ task = 'attest'; quarter = $Quarter; runDate = $AsOf.Substring(0, 10); builtAt = $AsOf; result = $result; counts = $counts; inputs = $inputs })
    [pscustomobject]@{ Result = $result; Counts = $counts; Findings = $fs; List = $sorted; Changes = @($changes); OutputPath = $OutputPath }
}

#endregion

#region Evidence

function Get-CyhRequirements { Get-CyhConfig -Name requirements }
function Test-CyhRunFolder {
    <#
    .SYNOPSIS
        Checks an attestation folder against its manifest: every listed file is present and unchanged, and
        no file is unlisted. Returns Ok, Detail and the manifest.
    .EXAMPLE
        Test-CyhRunFolder -Path out/q4
    #>
    param([Parameter(Mandatory)][string]$Path)
    $mp = Join-Path $Path 'manifest.json'
    if (-not (Test-Path -LiteralPath $mp)) { return [pscustomobject]@{ Ok = $false; Detail = "no manifest.json in $Path"; Manifest = $null } }
    $m = Read-CyhJson -Path $mp
    $root = (Resolve-Path -LiteralPath $Path).Path
    $bad = @()
    foreach ($k in $m.files.Keys) { $fp = Join-Path $root $k; if (-not (Test-Path -LiteralPath $fp)) { $bad += "$k missing" } elseif ((Get-CyhFileHash -Path $fp) -ne $m.files[$k]) { $bad += "$k changed" } }
    foreach ($x in (Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object Name -NE 'manifest.json')) { $rel = [IO.Path]::GetRelativePath($root, $x.FullName).Replace('\', '/'); if (-not $m.files.Contains($rel)) { $bad += "$rel not in the manifest" } }
    if ($bad.Count) { return [pscustomobject]@{ Ok = $false; Detail = ($bad -join '; '); Manifest = $m } }
    $ok = $m.result -eq 'Pass'
    [pscustomobject]@{ Ok = $ok; Detail = $(if ($ok) { "$($m.files.Count) files match the manifest" } else { "the attestation has $($m.counts.fail) Fail finding(s)" }); Manifest = $m }
}
function Update-CyhEvidenceSums {
    param([Parameter(Mandatory)][string]$EvidencePath)
    $root = (Resolve-Path -LiteralPath $EvidencePath).Path.TrimEnd('\', '/')
    $lines = foreach ($f in (Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object Name -NE 'SHA256SUMS' | Sort-Object { $_.FullName.Substring($root.Length + 1).Replace('\', '/') } -CaseSensitive)) {
        '{0}  {1}' -f (Get-CyhFileHash -Path $f.FullName), $f.FullName.Substring($root.Length + 1).Replace('\', '/')
    }
    Write-CyhText -Path (Join-Path $root 'SHA256SUMS') -Text (($lines -join "`n") + "`n")
    @($lines).Count
}
function Write-CyhEvidence {
    <#
    .SYNOPSIS
        Records one attestation folder as evidence: checks its manifest, copies it under runs/, and writes
        a timestamped record with the steps it covers, the directive action, the SP 800-53 controls and
        FedRAMP 20x KSIs, every file's SHA-256 and the SHA-256 of the record before it, so the records form
        a chain. Appends records.csv; rewrites SHA256SUMS. An attestation with Fail findings is recorded
        as Fail and never counts toward a package.
    .EXAMPLE
        Write-CyhEvidence -EvidencePath out/evidence -RunPath out/q4 -AsOf 2026-12-18T15:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$EvidencePath, [Parameter(Mandatory)][string]$RunPath, [Parameter(Mandatory)][string]$AsOf,
        [string]$Command = '', [string]$Operator = '', [string]$Note = '')
    $AsOf = ConvertTo-CyhUtc $AsOf
    $req = Get-CyhRequirements
    $t = Test-CyhRunFolder -Path $RunPath
    if (-not $t.Manifest) { throw $t.Detail }
    if ($t.Manifest.task -ne 'attest') { throw "No evidence step for task '$($t.Manifest.task)'." }
    $steps = @('ATTEST', 'EVIDENCE')
    New-Item -ItemType Directory -Force -Path (Join-Path $EvidencePath 'records') | Out-Null
    $prior = @(Get-ChildItem -LiteralPath (Join-Path $EvidencePath 'records') -Filter '*.json' -File | Sort-Object Name)
    $seq = $prior.Count + 1
    $prev = if ($prior.Count) { Get-CyhFileHash -Path $prior[-1].FullName } else { $null }
    $name = '{0:d4}-attest-{1}' -f $seq, $t.Manifest.quarter
    $dest = Join-Path $EvidencePath "runs/$name"
    if (Test-Path -LiteralPath $dest) { Remove-Item -Recurse -Force -LiteralPath $dest }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    Copy-Item -Path (Join-Path $RunPath '*') -Destination $dest -Recurse -Force
    $files = @(foreach ($k in $t.Manifest.files.Keys) { [ordered]@{ path = "runs/$name/$k"; sha256 = $t.Manifest.files[$k] } }) + @([ordered]@{ path = "runs/$name/manifest.json"; sha256 = (Get-CyhFileHash -Path (Join-Path $RunPath 'manifest.json')) })
    $controls = @($steps | ForEach-Object { $req.steps[$_].controls } | Sort-Object -Unique)
    $ksis = @($steps | ForEach-Object { $req.steps[$_].ksis } | Sort-Object -Unique)
    $directives = @($steps | ForEach-Object { $req.steps[$_]['mandates'] } | Where-Object { $_ } | Sort-Object -Unique)
    $rec = [ordered]@{
        schema = 'fmp-cyh-evidence/1'; sequence = $seq; recordedAt = $AsOf; task = 'attest'; quarter = $t.Manifest.quarter; runDate = $t.Manifest.runDate
        operator = $Operator; command = $Command.Trim(); result = $(if ($t.Ok) { 'Pass' } else { 'Fail' }); detail = $t.Detail; note = $Note
        steps = @($steps | ForEach-Object { [ordered]@{ id = $_; title = $req.steps[$_].title; mandates = @($req.steps[$_]['mandates'] | Where-Object { $_ }); controls = @($req.steps[$_].controls); ksis = @($req.steps[$_].ksis) } })
        directives = @($directives | ForEach-Object { [ordered]@{ id = $_; title = $req.source[$_].title } })
        controls = @($controls | ForEach-Object { [ordered]@{ id = $_; title = $req.controls[$_].title } }); ksis = $ksis
        claim = 'Supports the directive action and controls listed; the agency attests to CISA, and the agency''s assessor decides whether a control is satisfied. KSIs are FedRAMP 20x indicators for cloud service providers; this record lines the agency''s evidence up with them.'
        files = $files; previousRecordSha256 = $prev
    }
    $recPath = Join-Path $EvidencePath "records/$name.json"
    Write-CyhJson -Path $recPath -Value $rec
    $csv = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath((Join-Path $EvidencePath 'records.csv'))
    if (-not (Test-Path -LiteralPath $csv)) { Write-CyhText -Path $csv -Text "sequence,recordedAt,task,quarter,runDate,result,steps,controls,ksis,recordSha256,previousRecordSha256`n" }
    $line = (@($seq, $AsOf, 'attest', $t.Manifest.quarter, $t.Manifest.runDate, $rec.result, ($steps -join ' '), ($controls -join ' '), ($ksis -join ' '), (Get-CyhFileHash -Path $recPath), "$prev") | ForEach-Object { '"' + ("$_" -replace '"', '""') + '"' }) -join ','
    [IO.File]::AppendAllText($csv, $line + "`n", $script:Utf8)
    $null = Update-CyhEvidenceSums -EvidencePath $EvidencePath
    [pscustomobject]@{ Record = $recPath; Sequence = $seq; Result = $rec.result; Detail = $t.Detail; Steps = $steps; Controls = $controls; Ksis = $ksis }
}
function Test-CyhEvidence {
    <#
    .SYNOPSIS
        Checks an evidence folder: every file SHA256SUMS lists is unchanged and every file is listed; each
        record's files match their hashes; the chain is unbroken; and, with -Package and -Quarter, every
        step the package needs (config/requirements.json 'packages') has a passing record for that quarter.
    .EXAMPLE
        Test-CyhEvidence -EvidencePath out/evidence -Package quarterly -Quarter 2026-Q4
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$EvidencePath, [ValidateSet('quarterly')][string]$Package, [string]$Quarter)
    $rows = [Collections.Generic.List[object]]::new()
    $add = { param($id, $ok, $detail) $rows.Add([pscustomobject][ordered]@{ Check = $id; Status = $(if ($ok) { 'Pass' } else { 'Fail' }); Detail = $detail }) }
    $root = (Resolve-Path -LiteralPath $EvidencePath).Path.TrimEnd('\', '/')
    $sums = Join-Path $root 'SHA256SUMS'
    if (-not (Test-Path -LiteralPath $sums)) { & $add 'SUMS' $false 'no SHA256SUMS'; return $rows.ToArray() }
    $listed = @{}; $bad = @()
    foreach ($l in (Get-Content -LiteralPath $sums)) { if ($l -match '^([0-9a-f]{64})  (.+)$') { $listed[$Matches[2]] = $Matches[1] } }
    foreach ($f in (Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object Name -NE 'SHA256SUMS')) {
        $rel = $f.FullName.Substring($root.Length + 1).Replace('\', '/')
        if (-not $listed.Contains($rel)) { $bad += "$rel not listed" } elseif ($listed[$rel] -ne (Get-CyhFileHash -Path $f.FullName)) { $bad += "$rel changed" }
    }
    foreach ($k in $listed.Keys) { if (-not (Test-Path -LiteralPath (Join-Path $root $k))) { $bad += "$k missing" } }
    & $add 'SUMS' (-not $bad.Count) $(if ($bad.Count) { ($bad | Sort-Object) -join '; ' } else { "$($listed.Count) files match SHA256SUMS" })
    $recs = @(Get-ChildItem -LiteralPath (Join-Path $root 'records') -Filter '*.json' -File -ErrorAction SilentlyContinue | Sort-Object Name)
    $prev = $null; $chain = @(); $passed = @{}
    foreach ($r in $recs) {
        $j = Read-CyhJson -Path $r.FullName
        if ("$($j.previousRecordSha256)" -ne "$prev") { $chain += "$($r.Name) doesn't follow the record before it" }
        foreach ($f in @($j.files)) { $fp = Join-Path $root $f.path; if (-not (Test-Path -LiteralPath $fp) -or (Get-CyhFileHash -Path $fp) -ne $f.sha256) { $chain += "$($f.path) doesn't match $($r.Name)" } }
        if ($j.result -eq 'Pass' -and (-not $Quarter -or $j.quarter -eq $Quarter)) { foreach ($s in @($j.steps)) { $passed[$s.id] = $true } }
        $prev = Get-CyhFileHash -Path $r.FullName
    }
    & $add 'CHAIN' ($recs.Count -and -not $chain.Count) $(if (-not $recs.Count) { 'no records' } elseif ($chain.Count) { $chain -join '; ' } else { "$($recs.Count) records, chain unbroken" })
    if ($Package) {
        foreach ($s in (Get-CyhRequirements).packages[$Package]) { & $add "STEP-$s" $passed.Contains($s) $(if ($passed.Contains($s)) { "a passing record covers it$(if ($Quarter) { " for $Quarter" })" } else { "no passing record$(if ($Quarter) { " for $Quarter" })" }) }
    }
    $rows.ToArray()
}

#endregion

Export-ModuleMember -Function Read-CyhJson, Write-CyhJson, Get-CyhFileHash, ConvertTo-CyhUtc, Get-CyhConfig, ConvertTo-CyhNetwork, Test-CyhNetworkContains,
    Test-CyhPublic, ConvertTo-CyhName, Import-CyhSources, Invoke-CyhAttestation, Test-CyhRunFolder, Write-CyhEvidence, Test-CyhEvidence
