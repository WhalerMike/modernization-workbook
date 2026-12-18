#Requires -Version 7.1
<#
.SYNOPSIS
    Builds one quarter's Cyber Hygiene attestation (BOD 26-04, required action 4.2) from the source CSVs
    and, optionally, the Azure security kit's exposure register: attestation.csv, changes.csv,
    findings.csv/json, summary.md and manifest.json. Compares with last quarter's attestation.csv
    (-PreviousPath) and with CISA's attested scope from the weekly report (-CisaScopePath). Read-only:
    it sends nothing. Exit code 1 when a Fail finding means the list isn't ready to approve.
.EXAMPLE
    ./Invoke-CyhAttestation.ps1 -SourcePath tests/fixtures/q4 -Quarter 2026-Q4 -OutputPath out/q4 -PreviousPath out/q3/attestation.csv
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string[]]$SourcePath,
    [Parameter(Mandatory)][string]$Quarter,
    [Parameter(Mandatory)][string]$OutputPath,
    [string]$AzureRegisterPath,
    [string]$PreviousPath,
    [string]$CisaScopePath,
    [string]$ChangeReasonsPath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/CyberHygiene/CyberHygiene.psm1') -Force
$p = @{ SourcePath = $SourcePath; Quarter = $Quarter; OutputPath = $OutputPath; AsOf = $AsOf }
foreach ($k in 'AzureRegisterPath', 'PreviousPath', 'CisaScopePath', 'ChangeReasonsPath') { if ($PSBoundParameters[$k]) { $p[$k] = $PSBoundParameters[$k] } }
$r = Invoke-CyhAttestation @p
$c = $r.Counts
Write-Host ("{0}: {1} addresses and ranges, {2} domains ({3} host names checked, {4} left out)" -f $Quarter, $c.addresses, $c.domains, $c.hostnamesChecked, $c.excluded)
if ($PreviousPath) { Write-Host ("Since the previous quarter: {0} added, {1} removed" -f $c.added, $c.removed) }
Write-Host ("Findings: {0} Fail, {1} Warn, {2} Info" -f $c.fail, $c.warn, $c.info)
foreach ($f in @($r.Findings | Where-Object severity -NE 'Info')) { Write-Host ("  {0} {1,-4} {2}: {3}" -f $f.rule, $f.severity, $f.value, $f.detail) }
Write-Host ("Result: {0}. Written to {1}: attestation.csv, changes.csv, findings.csv, findings.json, summary.md, manifest.json" -f $r.Result, $OutputPath)
Write-Host 'The list is a map of the attack surface: keep it inside the boundary, never in a public repository.'
if ($r.Result -eq 'Fail') { exit 1 }
