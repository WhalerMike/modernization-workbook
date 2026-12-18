#Requires -Version 7.1
<#
.SYNOPSIS
    Records an attestation folder as evidence: checks its manifest, copies it under <EvidencePath>/runs,
    and writes a timestamped record with BOD 26-04 action 4.2, its NIST SP 800-53 Rev. 5 controls and
    FedRAMP 20x KSIs (config/requirements.json), every file's SHA-256, and the hash of the record before
    it. Appends records.csv and rewrites SHA256SUMS. With -Check, verifies the folder instead and, with
    -Package and -Quarter, that the quarter has a passing attestation.
.EXAMPLE
    ./Invoke-CyhEvidence.ps1 -EvidencePath out/evidence -RunPath out/q4 -AsOf 2026-12-18T15:00:00Z
.EXAMPLE
    ./Invoke-CyhEvidence.ps1 -EvidencePath out/evidence -Check -Package quarterly -Quarter 2026-Q4
#>
[CmdletBinding(DefaultParameterSetName = 'Record')]
param(
    [Parameter(Mandatory)][string]$EvidencePath,
    [Parameter(Mandatory, ParameterSetName = 'Record')][string]$RunPath,
    [Parameter(ParameterSetName = 'Record')][string]$AsOf = ([DateTime]::UtcNow.ToString('o')),
    [Parameter(ParameterSetName = 'Record')][string]$Command = '',
    [Parameter(ParameterSetName = 'Record')][string]$Operator = '',
    [Parameter(Mandatory, ParameterSetName = 'Check')][switch]$Check,
    [Parameter(ParameterSetName = 'Check')][ValidateSet('quarterly')][string]$Package,
    [Parameter(ParameterSetName = 'Check')][string]$Quarter
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/CyberHygiene/CyberHygiene.psm1') -Force

if ($Check) {
    $p = @{ EvidencePath = $EvidencePath }
    if ($Package) { $p.Package = $Package }
    if ($Quarter) { $p.Quarter = $Quarter }
    $rows = Test-CyhEvidence @p
    foreach ($r in $rows) { Write-Host ('{0,-12} {1,-4}  {2}' -f $r.Check, $r.Status, $r.Detail) }
    if (@($rows | Where-Object Status -EQ 'Fail').Count) { exit 1 }
    return
}
$e = Write-CyhEvidence -EvidencePath $EvidencePath -RunPath $RunPath -AsOf $AsOf -Command $Command -Operator $Operator
Write-Host ("Record {0}: {1} ({2}): {3}" -f $e.Sequence, $e.Result, ($e.Steps -join ', '), $e.Detail)
Write-Host ("Controls: {0}" -f ($e.Controls -join ', '))
Write-Host ("KSIs:     {0}" -f ($e.Ksis -join ', '))
Write-Host ("Written to {0}: records/, runs/, records.csv, SHA256SUMS" -f $EvidencePath)
