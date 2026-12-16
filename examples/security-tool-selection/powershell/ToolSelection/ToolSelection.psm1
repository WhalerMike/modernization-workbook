#Requires -Version 7.1
<#
    ToolSelection: a read-only kit for the security tool selection guide. It checks the records an agency keeps
    when it chooses between a security tool it owns and a specialist: the tool register against the tenant's
    licenses, the requirement record and pilot plan, FedRAMP status, coverage against the device inventory,
    test results, effort and cost, the gap and decision records, the change and the retirement. It scores
    nothing and picks no winner. Each run is a folder with a manifest that Invoke-TsEvidence.ps1 records as
    hashed, chained evidence with its NIST SP 800-53 Rev 5 controls and FedRAMP Key Security Indicators.

    The kit makes two reads, declared in config/calls.json: the tenant's licenses through Microsoft Graph and
    the public FedRAMP Marketplace data. Everything else is a file the agency exports. Fixture mode connects to
    nothing. Illustrative: tested against fixtures and fakes, not run against a live tenant.

    The functions live in parts/*.ps1, one file per subject; this file loads them and exports every function
    whose noun starts with Ts.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:KitRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$script:ConfigRoot = Join-Path $script:KitRoot 'config'

foreach ($part in (Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'parts') -Filter '*.ps1' | Sort-Object Name)) {
    . $part.FullName
}

Export-ModuleMember -Function '*-Ts*'
