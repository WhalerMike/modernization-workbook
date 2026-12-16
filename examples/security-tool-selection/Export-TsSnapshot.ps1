#Requires -Version 7.1
<#
.SYNOPSIS
    Writes a dated snapshot: the tenant's licenses through Microsoft Graph, and each candidate's listing in the
    public FedRAMP Marketplace data. Reads only. With -FixturePath it reads files and connects to nothing.
    Workbook Ch 01.
.EXAMPLE
    ./Export-TsSnapshot.ps1 -SettingsPath tests/fixtures/settings.lab.json -FixturePath tests/fixtures/tenant-june -OutputPath out/snapshot -AsOf 2026-06-22T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/snapshot',
    [string]$FixturePath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
$runner = if ($FixturePath) { New-TsFixtureRunner -Path $FixturePath } else { New-TsLiveRunner -Settings $s }
Export-TsSnapshot -Settings $s -Runner $runner -OutputPath $OutputPath -AsOf $AsOf | Show-TsResult
