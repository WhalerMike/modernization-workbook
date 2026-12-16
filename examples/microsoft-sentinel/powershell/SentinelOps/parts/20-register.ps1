# Chapter 02: the source register and the rule library it names.

# Rules Microsoft runs for you, by kind. They can't be in the agency's library.
$script:BuiltInKinds = @('Fusion', 'MicrosoftSecurityIncidentCreation', 'MLBehaviorAnalytics', 'ThreatIntelligence')

function ConvertTo-SnSpan {
    <#
    .SYNOPSIS
        A TimeSpan from the register's short form (30m, 4h, 1d) or an ISO 8601 duration (PT1H), or $null.
    .EXAMPLE
        ConvertTo-SnSpan '30m'
    #>
    param([AllowNull()][AllowEmptyString()][string]$Value)
    if ("$Value" -match '^\s*(\d+)\s*([mhd])\s*$') {
        $n = [int]$Matches[1]
        return $(switch ($Matches[2]) { 'm' { [TimeSpan]::FromMinutes($n) } 'h' { [TimeSpan]::FromHours($n) } 'd' { [TimeSpan]::FromDays($n) } })
    }
    if ("$Value" -cmatch '^P') { try { return [Xml.XmlConvert]::ToTimeSpan("$Value") } catch { return $null } }
    $null
}

function Format-SnSpan {
    <#
    .SYNOPSIS
        A TimeSpan as days, hours or minutes, whichever reads best.
    .EXAMPLE
        Format-SnSpan ([TimeSpan]::FromMinutes(90))
    #>
    param([Parameter(Mandatory)][TimeSpan]$Span)
    if ($Span.TotalHours -ge 48) { return "$(Format-SnNumber $Span.TotalDays '0.#') days" }
    if ($Span.TotalMinutes -ge 120) { return "$(Format-SnNumber $Span.TotalHours '0.#') hours" }
    "$([int]$Span.TotalMinutes) minutes"
}

function Get-SnRegister {
    <#
    .SYNOPSIS
        The source register (inputs.register): one row per source, with its rule IDs as a list.
    .EXAMPLE
        Get-SnRegister -Settings $s
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    foreach ($r in Read-SnCsv -Path (Get-SnInput -Settings $Settings -Name register)) {
        [pscustomobject][ordered]@{
            Source = "$($r.Source)".Trim(); Table = "$($r.Table)".Trim(); AnalyticsDays = (ConvertTo-SnNumber $r.AnalyticsDays); TotalDays = (ConvertTo-SnNumber $r.TotalDays)
            MaxSilence = (ConvertTo-SnSpan $r.MaxSilence); Owner = "$($r.Owner)".Trim()
            Rules = @("$($r.Rules)" -split '[;\s]+' | Where-Object { $_ }); Activities = @("$(Get-SnV $r 'Activities')" -split '[;\s]+' | Where-Object { $_ })
            Evidence = ("$(Get-SnV $r 'Evidence')".Trim() -ieq 'yes')
        }
    }
}

function Get-SnLibrary {
    <#
    .SYNOPSIS
        The rule library (inputs.library): one JSON file per rule, with id, name (the rule's GUID in the
        workspace), kind, tables and properties, the same properties the deployment sends.
    .EXAMPLE
        Get-SnLibrary -Settings $s | ForEach-Object id
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    $dir = Get-SnInput -Settings $Settings -Name library
    if (-not (Test-Path -LiteralPath $dir -PathType Container)) { throw "Rule library folder not found: $dir" }
    $seen = @{}
    foreach ($f in (Get-ChildItem -LiteralPath $dir -Filter '*.json' -File | Sort-Object Name)) {
        $r = Read-SnJson -Path $f.FullName
        foreach ($k in 'id', 'name', 'kind', 'tables', 'properties') { if (-not (Get-SnV $r $k)) { throw "$($f.Name) has no '$k'." } }
        foreach ($k in 'id', 'name') { if ($seen.Contains("$($r[$k])")) { throw "$($f.Name) repeats $k '$($r[$k])'." }; $seen["$($r[$k])"] = $true }
        $r
    }
}

function Invoke-SnRegister {
    <#
    .SYNOPSIS
        The source register against the guide's Gate 2: every row complete and at or above the floors in the
        settings (RG), two sources in one table agreeing on its days (TD), every rule on a row in the library
        and every library rule's tables on a row that names it (RX), and every M-26-14 baseline activity
        covered by a source and a rule (BA). Writes register.csv and activities.csv.
    .EXAMPLE
        Invoke-SnRegister -Settings $s -OutputPath out/register -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $reg = @(Get-SnRegister -Settings $Settings); $lib = @(Get-SnLibrary -Settings $Settings); $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $rows = [Collections.Generic.List[object]]::new(); $n = 0
    foreach ($r in $reg) {
        $n++; $bad = @()
        if (-not $r.Table) { $bad += 'no table' }
        if (-not $r.Owner) { $bad += 'no owner' }
        if ($null -eq $r.MaxSilence) { $bad += 'no MaxSilence (write 30m, 4h or 1d)' }
        if ($null -eq $r.AnalyticsDays) { $bad += 'no AnalyticsDays' } elseif ($r.AnalyticsDays -lt $Settings.minAnalyticsDays) { $bad += "searchable for $($r.AnalyticsDays) days; the floor is $($Settings.minAnalyticsDays)" }
        if ($null -eq $r.TotalDays) { $bad += 'no TotalDays' } elseif ($r.TotalDays -lt $Settings.minTotalDays) { $bad += "retrievable for $($r.TotalDays) days; the floor is $($Settings.minTotalDays)" }
        if ($null -ne $r.AnalyticsDays -and $null -ne $r.TotalDays -and $r.TotalDays -lt $r.AnalyticsDays) { $bad += 'TotalDays is less than AnalyticsDays' }
        $archive = ''
        if (-not $r.Rules.Count) { if ($why.Contains($r.Source)) { $archive = "; no rule: $($why[$r.Source].reason)" } else { $bad += 'no rule reads it, and no reason is written' } }
        $rows.Add((New-SnCheck -Id ('RG-{0:d2}' -f $n) -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject $r.Source -Detail $(if ($bad.Count) { $bad -join '; ' } else { "$($r.Table), $($r.AnalyticsDays) and $($r.TotalDays) days, owner $($r.Owner)$archive" })))
    }
    $n = 0
    foreach ($g in ($reg | Group-Object Table | Where-Object Count -GT 1)) {
        $n++
        $same = @($g.Group | ForEach-Object { "$($_.AnalyticsDays)/$($_.TotalDays)" } | Sort-Object -Unique).Count -eq 1
        $rows.Add((New-SnCheck -Id ('TD-{0:d2}' -f $n) -Status $(if ($same) { 'Pass' } else { 'Fail' }) -Subject (@($g.Group | ForEach-Object Source) -join ' and ') -Detail $(if ($same) { "share $($g.Name) and agree on its days" } else { "share $($g.Name) and ask for different days; a table has one setting, so give both rows the longer values" })))
    }
    $ids = @($lib | ForEach-Object id); $n = 0
    foreach ($id in @($reg | ForEach-Object { $_.Rules } | Sort-Object -Unique | Where-Object { $_ -notin $ids })) { $n++; $rows.Add((New-SnCheck -Id ('RX-{0:d2}' -f $n) -Status Fail -Subject $id -Detail 'on the register, and no such rule in the library')) }
    foreach ($r in $lib) {
        $n++
        $miss = @($r.tables | Where-Object { $t = $_; -not @($reg | Where-Object { $_.Table -eq $t -and $r.id -in $_.Rules }).Count })
        $rows.Add((New-SnCheck -Id ('RX-{0:d2}' -f $n) -Status $(if ($miss.Count) { 'Fail' } else { 'Pass' }) -Subject $r.id -Detail $(if ($miss.Count) { "reads $($miss -join ', '), and no row there names this rule" } else { "reads $($r.tables -join ', ')" })))
    }
    $acts = @(foreach ($a in (Read-SnJson -Path (Join-Path $script:ConfigRoot 'activities.json')).activities) {
            $src = @($reg | Where-Object { $a.id -in $_.Activities }); $rl = @($src | ForEach-Object { $_.Rules } | Sort-Object -Unique)
            $ok = $src.Count -and $rl.Count
            $rows.Add((New-SnCheck -Id "BA-$($a.id)" -Status $(if ($ok) { 'Pass' } else { 'Fail' }) -Subject $a.text -Detail $(if ($ok) { "$($src.Count) source(s), $($rl.Count) rule(s)" } elseif ($src.Count) { 'a source, but no rule' } else { 'no source' })))
            [pscustomobject][ordered]@{ Activity = $a.id; Text = $a.text; Sources = @($src | ForEach-Object Source); Rules = $rl }
        })
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'activities.csv') -Rows $acts -Columns Activity, Text, Sources, Rules
    Copy-Item -LiteralPath (Get-SnInput -Settings $Settings -Name register) -Destination (Join-Path $out 'register.csv')
    Complete-SnRun -Task register -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
