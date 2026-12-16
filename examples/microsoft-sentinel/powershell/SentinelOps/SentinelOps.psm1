#Requires -Version 7.1
<#
    SentinelOps: a read-only kit for the Microsoft Sentinel guide. It compares a workspace with the agency's own
    records: the source register, the rule library, the access list, the cost budget, the move record and the
    change log. Each check is a folder with a manifest that Invoke-SnEvidence.ps1 records as hashed, chained
    evidence with its NIST SP 800-53 Rev 5 controls and FedRAMP Key Security Indicators.

    The kit's only reads of Azure are declared in config/calls.json and happen in Export-SnSnapshot. Every other
    check reads that snapshot. Fixture mode connects to nothing. Illustrative: tested against fixtures and
    fakes, not run against a live workspace.

    The functions live in parts/*.ps1, one file per subject; this file loads them and exports every function
    whose noun starts with Sn.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:KitRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$script:ConfigRoot = Join-Path $script:KitRoot 'config'

foreach ($part in (Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'parts') -Filter '*.ps1' | Sort-Object Name)) {
    . $part.FullName
}

Export-ModuleMember -Function '*-Sn*'
