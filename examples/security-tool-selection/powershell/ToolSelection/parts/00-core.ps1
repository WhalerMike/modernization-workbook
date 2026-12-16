# Core: files, values, settings, the declared calls, the run folder and its manifest.

# ----------------------------------------------------------------------------- files and values

function Read-TsJson {
    <#
    .SYNOPSIS
        Reads a JSON file as hashtables and arrays; date-like strings stay strings.
    .EXAMPLE
        Read-TsJson -Path config/calls.json
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { throw "File not found: $Path" }
    ConvertFrom-TsJsonText -Text ([IO.File]::ReadAllText((Resolve-Path -LiteralPath $Path).Path))
}

function ConvertFrom-TsJsonText {
    <#
    .SYNOPSIS
        Parses JSON text as hashtables and arrays, keeping date-like strings as strings.
    .EXAMPLE
        ConvertFrom-TsJsonText -Text '{"a":1}'
    #>
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Text)
    $Text = $Text.TrimStart([char]0xFEFF)
    if (-not $Text.Trim()) { return $null }
    $p = @{ AsHashtable = $true; Depth = 100; NoEnumerate = $true }
    if ((Get-Command ConvertFrom-Json).Parameters.ContainsKey('DateKind')) { $p.DateKind = 'String' }
    , ($Text | ConvertFrom-Json @p)
}

function ConvertTo-TsStableOrder {
    <#
    .SYNOPSIS
        A value whose plain hashtables have their keys sorted, so JSON comes out the same on Windows and Linux.
    .EXAMPLE
        ConvertTo-TsStableOrder @{ b = 1; a = 2 }
    #>
    param([AllowNull()]$Value)
    if ($Value -is [Collections.Specialized.OrderedDictionary]) {
        $o = [ordered]@{}; foreach ($k in $Value.Keys) { $o[$k] = ConvertTo-TsStableOrder $Value[$k] }; return $o
    }
    if ($Value -is [Collections.IDictionary]) {
        $o = [ordered]@{}; foreach ($k in ($Value.Keys | Sort-Object { "$_" })) { $o["$k"] = ConvertTo-TsStableOrder $Value[$k] }; return $o
    }
    if ($Value -is [Collections.IList] -and $Value -isnot [string]) { return , @($Value | ForEach-Object { ConvertTo-TsStableOrder $_ }) }
    $Value
}

function Write-TsText {
    <#
    .SYNOPSIS
        Writes text as UTF-8 without a byte order mark, with LF line endings.
    .EXAMPLE
        Write-TsText -Path out/x.txt -Text 'hello'
    #>
    param([Parameter(Mandatory)][string]$Path, [Parameter(Mandatory)][AllowEmptyString()][string]$Text)
    $dir = Split-Path -Parent $Path
    if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    [IO.File]::WriteAllText($Path, ($Text -replace "`r`n", "`n"), [Text.UTF8Encoding]::new($false))
}

function Write-TsJson {
    <#
    .SYNOPSIS
        Writes a value as UTF-8 JSON without a byte order mark, with LF line endings and stable key order.
    .EXAMPLE
        Write-TsJson -Path out/x.json -Value @{ a = 1 }
    #>
    param([Parameter(Mandatory)][string]$Path, [AllowNull()]$Value)
    Write-TsText -Path $Path -Text ((ConvertTo-Json -InputObject (ConvertTo-TsStableOrder $Value) -Depth 50) + "`n")
}

function Write-TsCsv {
    <#
    .SYNOPSIS
        Writes rows as CSV (every value quoted, LF line endings, UTF-8 without BOM). An empty list writes the
        header given by -Columns.
    .EXAMPLE
        Write-TsCsv -Path out/x.csv -Rows $rows -Columns Id, Status
    #>
    param([Parameter(Mandatory)][string]$Path, [AllowNull()][AllowEmptyCollection()][object[]]$Rows, [Parameter(Mandatory)][string[]]$Columns)
    $q = { param($v) '"' + ("$v" -replace '"', '""') + '"' }
    $lines = [Collections.Generic.List[string]]::new()
    $lines.Add((($Columns | ForEach-Object { & $q $_ }) -join ','))
    foreach ($r in @($Rows)) {
        if ($null -eq $r) { continue }
        $lines.Add((($Columns | ForEach-Object { $v = Get-TsV $r $_; if ($v -is [Collections.IList] -and $v -isnot [string]) { $v = ($v -join '; ') }; & $q $v }) -join ','))
    }
    Write-TsText -Path $Path -Text (($lines -join "`n") + "`n")
}

function Read-TsCsv {
    <#
    .SYNOPSIS
        Reads a CSV the agency keeps (a register, a plan); a missing file throws with its path.
    .EXAMPLE
        Read-TsCsv -Path tests/fixtures/inputs/tools.csv
    #>
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { throw "File not found: $Path" }
    @(Import-Csv -LiteralPath $Path)
}

function Get-TsFileHash {
    <#
    .SYNOPSIS
        The lowercase hexadecimal SHA-256 of a file.
    .EXAMPLE
        Get-TsFileHash -Path config/calls.json
    #>
    param([Parameter(Mandatory)][string]$Path)
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-TsV {
    <#
    .SYNOPSIS
        A value by name from a hashtable or object, matching the name case-insensitively, or $null. With
        several names, the first one present wins (an export's property names can differ by module version).
    .EXAMPLE
        Get-TsV @{ mode = 'Enable' } 'Mode'
    #>
    param([AllowNull()]$Item, [Parameter(Mandatory)][string[]]$Name)
    if ($null -eq $Item) { return $null }
    foreach ($n in $Name) {
        if ($Item -is [Collections.IDictionary]) {
            foreach ($k in $Item.Keys) { if ("$k" -ieq $n) { return $Item[$k] } }
            continue
        }
        $p = $Item.PSObject.Properties | Where-Object { $_.Name -ieq $n } | Select-Object -First 1
        if ($p) { return $p.Value }
    }
    $null
}

function ConvertTo-TsList {
    <#
    .SYNOPSIS
        Always a list: $null is empty, one object is a list of one (ConvertTo-Json writes one result as an
        object, not an array).
    .EXAMPLE
        ConvertTo-TsList (Read-TsJson -Path skus.json)
    #>
    param([AllowNull()]$Value)
    if ($null -eq $Value) { return , @() }
    if ($Value -is [Collections.IList] -and $Value -isnot [string]) { return , @($Value) }
    , @($Value)
}

function ConvertTo-TsUtc {
    <#
    .SYNOPSIS
        Parses a date (string or DateTime) as UTC and returns it as yyyy-MM-ddTHH:mm:ssZ.
    .EXAMPLE
        ConvertTo-TsUtc '2026-12-15T12:00:00Z'
    #>
    param([Parameter(Mandatory)]$Value)
    $d = if ($Value -is [DateTime]) { $Value } else { [DateTime]::Parse("$Value", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal -bor [Globalization.DateTimeStyles]::AssumeUniversal) }
    $d.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", [Globalization.CultureInfo]::InvariantCulture)
}

function Get-TsDate {
    <#
    .SYNOPSIS
        Parses a date as a UTC DateTime.
    .EXAMPLE
        Get-TsDate '2026-12-15'
    #>
    param([Parameter(Mandatory)]$Value)
    [DateTime]::Parse((ConvertTo-TsUtc $Value), [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal)
}

function Test-TsPlaceholder {
    <#
    .SYNOPSIS
        True when a value is empty or still a template placeholder such as <tenant-id>.
    .EXAMPLE
        Test-TsPlaceholder '<tenant-id>'
    #>
    param([AllowNull()][AllowEmptyString()][string]$Value)
    (-not $Value) -or ($Value -match '^<.*>$')
}

# ----------------------------------------------------------------------------- settings

# The clouds the kit runs in. The program's tenant is Microsoft 365 GCC (Moderate); 'commercial' is for a
# commercial test tenant. Both use the worldwide Microsoft Graph endpoint. Any other name throws; there is no
# default.
$script:Clouds = @('gcc', 'commercial')

function Read-TsSettings {
    <#
    .SYNOPSIS
        Reads a settings file and checks it: environment lab, test or production; cloud gcc or commercial; the
        tenant; the security function the case is about; the inputs, resolved against the settings file's own
        folder. Throws on anything missing.
    .EXAMPLE
        Read-TsSettings -Path tests/fixtures/settings.lab.json
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path)
    $s = Read-TsJson -Path $Path
    $dir = Split-Path -Parent (Resolve-Path -LiteralPath $Path).Path
    if ("$($s.environment)" -cnotin @('lab', 'test', 'production')) { throw "settings.environment must be lab, test or production, not '$($s.environment)'." }
    if ("$($s.cloud)" -cnotin $script:Clouds) { throw "Unknown cloud '$($s.cloud)'. Use gcc or commercial." }
    foreach ($k in 'tenantId', 'tenantDomain', 'function') { if (Test-TsPlaceholder "$($s[$k])") { throw "The settings file has no $k." } }
    $null = Get-TsFunction -Id "$($s.function)"
    if (-not $s.Contains('inputs')) { $s.inputs = @{} }
    foreach ($k in @($s.inputs.Keys)) {
        $v = "$($s.inputs[$k])"
        if ((Test-TsPlaceholder $v) -or [IO.Path]::IsPathRooted($v)) { continue }
        $s.inputs[$k] = [IO.Path]::GetFullPath((Join-Path $dir $v))
    }
    foreach ($k in 'baselinePath', 'outputRoot') {
        $v = "$(Get-TsV $s $k)"
        if (-not (Test-TsPlaceholder $v) -and -not [IO.Path]::IsPathRooted($v)) { $s[$k] = [IO.Path]::GetFullPath((Join-Path $dir $v)) }
    }
    foreach ($d in @(@('maxAgeDays', 7), @('renewalWarnDays', 180), @('minPilotDays', 30), @('costYears', 3))) { if (-not $s.Contains($d[0])) { $s[$d[0]] = $d[1] } }
    $s._path = (Resolve-Path -LiteralPath $Path).Path
    $s
}

function Get-TsFunction {
    <#
    .SYNOPSIS
        The security functions in config/functions.json, or the one with -Id: its name and the Microsoft service
        plans that provide it.
    .EXAMPLE
        (Get-TsFunction -Id endpoint-detection).name
    #>
    [CmdletBinding()]
    param([string]$Id)
    $all = @((Read-TsJson -Path (Join-Path $script:ConfigRoot 'functions.json')).functions)
    if (-not $Id) { return $all }
    $f = @($all | Where-Object { $_.id -eq $Id })
    if (-not $f.Count) { throw "Function '$Id' isn't in config/functions.json. Use one of: $(@($all | ForEach-Object id) -join ', ')." }
    $f[0]
}

function Test-TsInput {
    <#
    .SYNOPSIS
        True when the settings name an input and its file or folder exists.
    .EXAMPLE
        Test-TsInput -Settings $s -Name decision
    #>
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$Name)
    $v = if ($Settings.inputs.Contains($Name)) { "$($Settings.inputs[$Name])" } else { '' }
    (-not (Test-TsPlaceholder $v)) -and (Test-Path -LiteralPath $v)
}

function Get-TsInput {
    <#
    .SYNOPSIS
        One input file's path from the settings (inputs.<name>). Throws when the settings name none.
    .EXAMPLE
        Get-TsInput -Settings $s -Name tools
    #>
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$Name)
    $v = if ($Settings.inputs.Contains($Name)) { "$($Settings.inputs[$Name])" } else { '' }
    if (Test-TsPlaceholder $v) { throw "The settings file names no '$Name' input (inputs.$Name)." }
    $v
}

# ----------------------------------------------------------------------------- calls and the snapshot

function Get-TsRequiredPermission {
    <#
    .SYNOPSIS
        What each read needs: its cmdlet or address, permission, role and documentation page.
    .EXAMPLE
        Get-TsRequiredPermission
    #>
    foreach ($c in (Read-TsJson -Path (Join-Path $script:ConfigRoot 'calls.json')).calls) {
        [pscustomobject][ordered]@{ Read = $c.id; Cmdlet = $c.cmdlet; Permission = $c.permission; Writes = $c.writes; Doc = $c.doc }
    }
}

function Get-TsRecordHash {
    <#
    .SYNOPSIS
        The SHA-256 of a record's text with LF line endings, so the same record has the same hash on Windows and
        Linux. The pilot plan quotes the requirement record's hash.
    .EXAMPLE
        Get-TsRecordHash -Path tests/fixtures/case/requirement.json
    #>
    param([Parameter(Mandatory)][string]$Path)
    $text = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $Path).Path).TrimStart([char]0xFEFF) -replace "`r`n", "`n"
    [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($text))).ToLowerInvariant()
}

function ConvertTo-TsNumber {
    <#
    .SYNOPSIS
        A number from a CSV value, read the same in every culture; $null when it isn't one.
    .EXAMPLE
        ConvertTo-TsNumber '12.5'
    #>
    param([AllowNull()][AllowEmptyString()]$Value)
    $n = 0.0
    if ([double]::TryParse("$Value", [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$n)) { return $n }
    $null
}

function Format-TsNumber {
    <#
    .SYNOPSIS
        A number as text, the same in every culture.
    .EXAMPLE
        Format-TsNumber 1234.5 '#,0.##'
    #>
    param([Parameter(Mandatory)][double]$Value, [string]$Format = '0.##')
    $Value.ToString($Format, [Globalization.CultureInfo]::InvariantCulture)
}

# ----------------------------------------------------------------------------- the run folder

function New-TsRunFolder {
    <#
    .SYNOPSIS
        Creates a run folder, or empties one an earlier run made, and returns its full path. Refuses to empty a
        folder that has files and no manifest.json: the kit didn't make it.
    .EXAMPLE
        New-TsRunFolder -OutputPath out/inventory
    #>
    param([Parameter(Mandatory)][string]$OutputPath)
    if (Test-Path -LiteralPath $OutputPath) {
        if (@(Get-ChildItem -LiteralPath $OutputPath -Force).Count -and -not (Test-Path -LiteralPath (Join-Path $OutputPath 'manifest.json'))) {
            throw "'$OutputPath' has files this kit didn't write. Name a new folder."
        }
        Remove-Item -Recurse -Force -LiteralPath $OutputPath
    }
    New-Item -ItemType Directory -Force -Path $OutputPath | Out-Null
    (Resolve-Path -LiteralPath $OutputPath).Path
}

function New-TsCheck {
    <#
    .SYNOPSIS
        One check result: Id, Status (Pass, Fail, Warn, Info), Subject and Detail.
    .EXAMPLE
        New-TsCheck -Id FN-01 -Status Pass -Subject 'Email security' -Detail 'one tool'
    #>
    param([Parameter(Mandatory)][string]$Id, [Parameter(Mandatory)][ValidateSet('Pass', 'Fail', 'Warn', 'Info')][string]$Status, [string]$Subject = '', [string]$Detail = '')
    [pscustomobject][ordered]@{ Id = $Id; Status = $Status; Subject = $Subject; Detail = $Detail }
}

function Write-TsManifest {
    <#
    .SYNOPSIS
        Writes manifest.json in a run folder: the task, time, mode, environment, cloud, the result, the
        snapshot it read with that snapshot's manifest hash, and the SHA-256 of every other file.
    .EXAMPLE
        Write-TsManifest -OutputPath out/inventory -Task inventory -AsOf 2026-12-15T12:00:00Z -Settings $s -Result Fail
    #>
    param([Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$Task, [Parameter(Mandatory)][string]$AsOf,
        [Parameter(Mandatory)][hashtable]$Settings, [string]$Result = 'Pass', [string]$Mode = 'Fixture', [string]$SnapshotPath = '', [hashtable]$Extra = @{})
    $root = (Resolve-Path -LiteralPath $OutputPath).Path.TrimEnd('\', '/')
    $files = [ordered]@{}
    foreach ($f in (Get-ChildItem -LiteralPath $root -Recurse -File | Where-Object Name -NE 'manifest.json' | Sort-Object { $_.FullName.Substring($root.Length + 1).Replace('\', '/') })) {
        $files[$f.FullName.Substring($root.Length + 1).Replace('\', '/')] = Get-TsFileHash -Path $f.FullName
    }
    $snap = $null
    if ($SnapshotPath) {
        $sm = Join-Path $SnapshotPath 'manifest.json'
        $snap = [ordered]@{ path = (Split-Path -Leaf (Resolve-Path -LiteralPath $SnapshotPath).Path); manifestSha256 = $(if (Test-Path -LiteralPath $sm) { Get-TsFileHash -Path $sm } else { $null }) }
    }
    $m = [ordered]@{
        schema = 'fmp-ts-manifest/1'; task = $Task; asOf = (ConvertTo-TsUtc $AsOf); mode = $Mode; environment = "$($Settings.environment)"
        cloud = "$($Settings.cloud)"; kit = 'examples/security-tool-selection'; result = $Result; snapshot = $snap; files = $files
    }
    foreach ($k in ($Extra.Keys | Sort-Object)) { $m[$k] = $Extra[$k] }
    Write-TsJson -Path (Join-Path $root 'manifest.json') -Value $m
    Get-Item -LiteralPath (Join-Path $root 'manifest.json')
}

function Complete-TsRun {
    <#
    .SYNOPSIS
        Ends a check's run: writes results.csv, the manifest (Fail when any row failed), and returns the run.
    .EXAMPLE
        Complete-TsRun -Task inventory -Rows $rows -OutputPath $out -AsOf $AsOf -Settings $s -SnapshotPath $snap
    #>
    param([Parameter(Mandatory)][string]$Task, [AllowEmptyCollection()][object[]]$Rows, [Parameter(Mandatory)][string]$OutputPath,
        [Parameter(Mandatory)][string]$AsOf, [Parameter(Mandatory)][hashtable]$Settings, [string]$SnapshotPath = '', [string]$Mode = 'Fixture')
    $Rows = @($Rows | Where-Object { $null -ne $_ })
    Write-TsCsv -Path (Join-Path $OutputPath 'results.csv') -Rows $Rows -Columns Id, Status, Subject, Detail
    $result = if (@($Rows | Where-Object Status -EQ 'Fail').Count) { 'Fail' } else { 'Pass' }
    $null = Write-TsManifest -OutputPath $OutputPath -Task $Task -AsOf $AsOf -Settings $Settings -Result $result -Mode $Mode -SnapshotPath $SnapshotPath
    [pscustomobject]@{ Task = $Task; Result = $result; Rows = $Rows; OutputPath = $OutputPath }
}

function Get-TsRequirements {
    <#
    .SYNOPSIS
        config/requirements.json: each step's NIST SP 800-53 Rev 5 controls and KSIs, and the steps each stage
        must have evidence for.
    .EXAMPLE
        (Get-TsRequirements).steps.INVENTORY.controls
    #>
    Read-TsJson -Path (Join-Path $script:ConfigRoot 'requirements.json')
}
