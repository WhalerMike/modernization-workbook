# Chapter 02: the requirement record and the pilot plan.

function Get-TsRequirement {
    <#
    .SYNOPSIS
        The requirement record (inputs.requirement), checked to be for the settings' function.
    .EXAMPLE
        (Get-TsRequirement -Settings $s).requirements.Count
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    $r = Read-TsJson -Path (Get-TsInput -Settings $Settings -Name requirement)
    if ("$($r.function)" -ne "$($Settings.function)") { throw "The requirement record is for '$($r.function)' and the settings are for '$($Settings.function)'." }
    $r
}

function Get-TsCandidate {
    <#
    .SYNOPSIS
        The shortlist (inputs.candidates): the tools still on it or, with -All, the dropped ones too.
    .EXAMPLE
        Get-TsCandidate -Settings $s | ForEach-Object id
    #>
    param([Parameter(Mandatory)][hashtable]$Settings, [switch]$All)
    $c = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name candidates))
    if ($All) { $c } else { @($c | Where-Object { $_.disposition -eq 'keep' }) }
}

function Invoke-TsRequirement {
    <#
    .SYNOPSIS
        Checks the requirement record and, when the settings name one, the pilot plan: every requirement has a
        source, a test and a pass mark; no product is named; both records were signed, in order, before the
        pilot started; every must has a test; and the requirement record hasn't changed since the plan quoted
        its hash.
    .EXAMPLE
        Invoke-TsRequirement -Settings $s -OutputPath out/requirement -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $rec = Get-TsRequirement -Settings $Settings
    $hash = Get-TsRecordHash -Path (Get-TsInput -Settings $Settings -Name requirement)
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new()
    $names = @(
        if (Test-TsInput -Settings $Settings -Name tools) { Read-TsCsv -Path $Settings.inputs.tools | ForEach-Object { $_.tool; $_.vendor } }
        if (Test-TsInput -Settings $Settings -Name candidates) { Read-TsCsv -Path $Settings.inputs.candidates | ForEach-Object { $_.tool } }
    ) | Where-Object { "$_".Trim().Length -ge 3 } | Sort-Object -Unique
    foreach ($q in @($rec.requirements)) {
        $bad = @()
        if ("$($q.type)" -cnotin 'must', 'should') { $bad += "type '$($q.type)' isn't must or should" }
        if ("$($q.kind)" -cnotin 'coverage', 'detection', 'timed', 'check') { $bad += "kind '$($q.kind)' isn't coverage, detection, timed or check" }
        foreach ($k in 'source', 'test', 'passMark') { if (-not "$(Get-TsV $q $k)".Trim()) { $bad += "no $k" } }
        if ("$($q.kind)" -in 'coverage', 'timed' -and "$(Get-TsV $q 'passMark')".Trim() -and $null -eq (ConvertTo-TsNumber (Get-TsV $q 'passMark'))) { $bad += 'passMark must be a number' }
        $said = @($names | Where-Object { "$($q.text) $(Get-TsV $q 'test')" -match ('(?<!\w)' + [regex]::Escape($_) + '(?!\w)') })
        if ($said.Count) { $bad += "names a product or vendor: $($said -join ', ')" }
        $rows.Add((New-TsCheck -Id $q.id -Status $(if ($bad.Count) { 'Fail' } else { 'Pass' }) -Subject "$($q.type): $($q.text)" -Detail $(if ($bad.Count) { $bad -join '; ' } else { "$($q.source); pass mark $($q.passMark)" })))
    }
    $sign = $rec.signed
    $gone = @(foreach ($k in 'ciso', 'platformOwner', 'on') { if (Test-TsPlaceholder "$(Get-TsV $sign $k)") { $k } })
    $rows.Add((New-TsCheck -Id 'SIGN' -Status $(if ($gone.Count) { 'Fail' } else { 'Pass' }) -Subject 'Requirement record signed' -Detail $(if ($gone.Count) { "missing: $($gone -join ', ')" } else { "$($sign.on), by the CISO and the platform owner" })))
    if (Test-TsInput -Settings $Settings -Name pilot) {
        $p = Read-TsJson -Path $Settings.inputs.pilot
        $musts = @($rec.requirements | Where-Object { $_.type -eq 'must' -and $_.kind -ne 'coverage' } | ForEach-Object { $_.id })
        $tested = @($p.tests | ForEach-Object { $_.requirement } | Sort-Object -Unique)
        $none = @($musts | Where-Object { $_ -notin $tested })
        $lost = @($tested | Where-Object { $_ -notin @($rec.requirements | ForEach-Object { $_.id }) })
        $rows.Add((New-TsCheck -Id 'PLAN-01' -Status $(if ($none.Count + $lost.Count) { 'Fail' } else { 'Pass' }) -Subject 'Every must has a test' -Detail $(if ($none.Count) { "no test for $($none -join ', ')" } elseif ($lost.Count) { "tests name requirements the record doesn't have: $($lost -join ', ')" } else { "$(@($p.tests).Count) test(s); coverage is measured, not tested" })))
        $order = (-not $gone.Count) -and -not (Test-TsPlaceholder "$($p.signed.on)") -and (Get-TsDate $sign.on) -le (Get-TsDate $p.signed.on) -and (Get-TsDate $p.signed.on) -lt (Get-TsDate $p.start)
        $rows.Add((New-TsCheck -Id 'PLAN-02' -Status $(if ($order) { 'Pass' } else { 'Fail' }) -Subject 'Signed before the pilot started' -Detail "record $($sign.on), plan $($p.signed.on), start $($p.start)"))
        $same = "$($p.requirementSha256)" -eq $hash
        $rows.Add((New-TsCheck -Id 'PLAN-03' -Status $(if ($same) { 'Pass' } else { 'Fail' }) -Subject 'Pass marks unchanged' -Detail $(if ($same) { 'the requirement record is the one the plan quotes' } else { "the plan quotes another version; this record's hash is $hash" })))
        $days = [int]((Get-TsDate $p.end) - (Get-TsDate $p.start)).TotalDays
        $rows.Add((New-TsCheck -Id 'PLAN-04' -Status $(if ($days -ge [int]$Settings.minPilotDays) { 'Pass' } else { 'Warn' }) -Subject 'Pilot length' -Detail "$days days; the settings ask for $($Settings.minPilotDays)"))
        $stop = @($p.backoutTriggers | Where-Object { "$_".Trim() }).Count
        $rows.Add((New-TsCheck -Id 'PLAN-05' -Status $(if ($stop) { 'Pass' } else { 'Fail' }) -Subject 'Backout triggers' -Detail "$stop listed"))
    }
    Complete-TsRun -Task requirement -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings
}
