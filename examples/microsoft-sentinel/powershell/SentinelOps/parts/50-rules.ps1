# Chapter 05: the rules in the workspace against the library.

function ConvertTo-SnComparable {
    <#
    .SYNOPSIS
        A rule property as text that two copies of the same setting share: line endings and trailing spaces
        dropped, ISO durations in minutes, objects with sorted keys and no empty values.
    .EXAMPLE
        ConvertTo-SnComparable 'PT60M'
    #>
    param([AllowNull()]$Value)
    if ($null -eq $Value) { return '' }
    if ($Value -is [string]) {
        if ($Value -cmatch '^P(\d|T)') { $s = ConvertTo-SnSpan $Value; if ($null -ne $s) { return "$($s.TotalMinutes) minutes" } }
        return ((($Value -replace "`r`n", "`n") -split "`n" | ForEach-Object { $_.TrimEnd() }) -join "`n").Trim()
    }
    if ($Value -is [Collections.IDictionary]) {
        $parts = @(foreach ($k in ($Value.Keys | Sort-Object { "$_".ToLowerInvariant() })) { $v = ConvertTo-SnComparable $Value[$k]; if ($v -ne '') { "$("$k".ToLowerInvariant())=$v" } })
        return $(if ($parts.Count) { "{$($parts -join ',')}" } else { '' })
    }
    if ($Value -is [Collections.IList]) { return $(if ($Value.Count) { "[$(@($Value | ForEach-Object { ConvertTo-SnComparable $_ }) -join ',')]" } else { '' }) }
    "$Value"
}

function Get-SnRuleHash {
    <#
    .SYNOPSIS
        A library rule's version: the first 12 characters of the SHA-256 of its properties. A test record
        quotes it, so a rule that changed after its test shows up.
    .EXAMPLE
        Get-SnRuleHash -Rule @(Get-SnLibrary -Settings $s)[0]
    #>
    param([Parameter(Mandatory)]$Rule)
    # Turning incidents on is the promotion a test leads to, so it doesn't make the test out of date.
    $p = @{}; foreach ($k in $Rule.properties.Keys) { if ($k -ne 'incidentConfiguration') { $p[$k] = $Rule.properties[$k] } }
    (Get-SnTextHash (ConvertTo-SnComparable $p)).Substring(0, 12)
}

function Test-SnSame {
    <#
    .SYNOPSIS
        True when a deployed value matches the library's. An object matches when every setting the library
        gives matches; settings only the service adds are ignored. A list must match item by item.
    .EXAMPLE
        Test-SnSame -Library @{ createIncident = $true } -Deployed @{ createIncident = $true; groupingConfiguration = @{} }
    #>
    param([AllowNull()]$Library, [AllowNull()]$Deployed)
    if ($Library -is [Collections.IDictionary]) {
        foreach ($k in $Library.Keys) {
            # Indexed directly: a one-item list returned by a function would come back as its item.
            $match = if ($Deployed -is [Collections.IDictionary]) { @($Deployed.Keys | Where-Object { "$_" -ieq "$k" })[0] } else { $null }
            $value = $null; if ($null -ne $match) { $value = $Deployed[$match] }
            if (-not (Test-SnSame -Library $Library[$k] -Deployed $value)) { return $false }
        }
        return $true
    }
    if ($Library -is [Collections.IList]) {
        if ($Deployed -isnot [Collections.IList]) { return (-not $Library.Count -and $null -eq $Deployed) }
        if ($Library.Count -ne $Deployed.Count) { return $false }
        for ($i = 0; $i -lt $Library.Count; $i++) { if (-not (Test-SnSame -Library $Library[$i] -Deployed $Deployed[$i])) { return $false } }
        return $true
    }
    (ConvertTo-SnComparable $Library) -ceq (ConvertTo-SnComparable $Deployed)
}

function Compare-SnRule {
    <#
    .SYNOPSIS
        The settings the library gives that the deployed rule doesn't match, by property name.
    .EXAMPLE
        Compare-SnRule -Library $rule -Deployed $deployed
    #>
    param([Parameter(Mandatory)]$Library, [Parameter(Mandatory)]$Deployed)
    if ("$($Library.kind)" -ne "$($Deployed.kind)") { 'kind' }
    foreach ($k in $Library.properties.Keys) { if (-not (Test-SnSame -Library @{ $k = $Library.properties[$k] } -Deployed $Deployed.properties)) { "$k" } }
}

function Test-SnNameInQuery {
    <#
    .SYNOPSIS
        True when a query reads a table or function by that name, as a whole word.
    .EXAMPLE
        Test-SnNameInQuery -Query 'SigninLogs | take 1' -Name SigninLogs
    #>
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Query, [Parameter(Mandatory)][string]$Name)
    $Query -match "(?<![A-Za-z0-9_])$([regex]::Escape($Name))(?![A-Za-z0-9_])"
}

function Invoke-SnRules {
    <#
    .SYNOPSIS
        The workspace's rules against the library: each library rule deployed with the same query and settings
        (DR), each rule's query reading the tables its file declares (TQ), each rule fired in a test of its
        present version (TS), and no rule in the workspace that the library doesn't have (XR). Writes
        rules.csv and extra-rules.csv.
    .EXAMPLE
        Invoke-SnRules -Settings $s -SnapshotPath out/snapshot -OutputPath out/rules -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath; $lib = @(Get-SnLibrary -Settings $Settings); $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $tests = @(if (Test-SnInput -Settings $Settings -Name ruleTests) { Read-SnCsv -Path $Settings.inputs.ruleTests | Where-Object { "$($_.firedOn)".Trim() } })
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    $rep = @(foreach ($r in $lib) {
            $n++; $no = '{0:d2}' -f $n
            $d = @($snap.rules.items | Where-Object { $_.name -eq $r.name }) | Select-Object -First 1
            $diff = @(if ($d) { Compare-SnRule -Library $r -Deployed $d })
            $auto = $d -and "$(Get-SnV $d.properties 'displayName')" -match '^AUTO DISABLED'
            $state = if (-not $d) { 'not in the workspace' } elseif ($auto) { 'turned off by Sentinel after repeated failures' } elseif ($diff.Count) { "differs from the library: $($diff -join ', ')" } else { 'same' }
            $inc = [bool](Get-SnV (Get-SnV $r.properties 'incidentConfiguration') 'createIncident')
            $rows.Add((New-SnCheck -Id "DR-$no" -Status $(if ($state -eq 'same') { 'Pass' } else { 'Fail' }) -Subject $r.id -Detail $(if ($state -eq 'same') { "same as the library; $(if ($r.properties.enabled) { 'on' } else { 'off' }), $(if ($inc) { 'makes incidents' } else { 'alert only' })" } else { $state })))
            # A query can read a table through a function, such as an ASIM parser. The library file names it.
            $through = @(Get-SnV $r 'functions' | Where-Object { $_ -and (Test-SnNameInQuery -Query "$($r.properties.query)" -Name $_) })
            $lost = @(if (-not $through.Count) { $r.tables | Where-Object { -not (Test-SnNameInQuery -Query "$($r.properties.query)" -Name $_) } })
            if ($lost.Count) { $rows.Add((New-SnCheck -Id "TQ-$no" -Status Fail -Subject $r.id -Detail "its file declares $($lost -join ', '), and its query doesn't read it")) }
            $h = Get-SnRuleHash -Rule $r
            $mine = @($tests | Where-Object { $_.rule -eq $r.id } | Sort-Object { Get-SnDate $_.firedOn }) | Select-Object -Last 1
            $ts = if (-not $mine) { 'no test on record in which it fired' } elseif ("$($mine.version)" -ne $h) { "changed since it fired on $($mine.firedOn): version $h, tested $($mine.version)" } elseif (((Get-SnDate $AsOf) - (Get-SnDate $mine.firedOn)).TotalDays -gt [double]$Settings.ruleTestMaxAgeDays) { "last fired on $($mine.firedOn), more than $($Settings.ruleTestMaxAgeDays) days ago" } else { '' }
            $rows.Add((New-SnCheck -Id "TS-$no" -Status $(if ($ts) { 'Fail' } else { 'Pass' }) -Subject $r.id -Detail $(if ($ts) { $ts } else { "fired in a test on $($mine.firedOn), version $h" })))
            [pscustomobject][ordered]@{ Id = $r.id; Name = $r.name; Version = $h; Workspace = $state; Differs = $diff; LastTest = $(if ($mine) { $mine.firedOn } else { '' }) }
        })
    $n = 0
    $extra = @(foreach ($d in ($snap.rules.items | Where-Object { $_.name -notin @($lib | ForEach-Object name) } | Sort-Object { "$(Get-SnV $_.properties 'displayName')" })) {
            $n++; $t = "$(Get-SnV $d.properties 'displayName')"; $mod = "$(Get-SnV $d.properties 'lastModifiedUtc')"
            $reason = if ($why.Contains("rule:$t")) { "$($why["rule:$t"].reason)" } else { '' }
            $builtIn = "$($d.kind)" -in $script:BuiltInKinds
            $rows.Add((New-SnCheck -Id ('XR-{0:d2}' -f $n) -Status $(if ($builtIn -or $reason) { 'Pass' } else { 'Fail' }) -Subject $t -Detail $(if ($builtIn) { "built-in: $($d.kind)" } elseif ($reason) { $reason } else { "in the workspace and not in the library$(if ($mod) { "; last changed $((ConvertTo-SnUtc $mod).Substring(0, 10))" })" })))
            [pscustomobject][ordered]@{ Name = $d.name; Rule = $t; Kind = $d.kind; Enabled = "$(Get-SnV $d.properties 'enabled')"; LastModified = $mod; Reason = $reason }
        })
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'rules.csv') -Rows $rep -Columns Id, Name, Version, Workspace, Differs, LastTest
    Write-SnCsv -Path (Join-Path $out 'extra-rules.csv') -Rows $extra -Columns Name, Rule, Kind, Enabled, LastModified, Reason
    Complete-SnRun -Task rules -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
