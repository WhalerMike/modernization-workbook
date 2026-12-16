#Requires -Version 7.1
<#
.SYNOPSIS
    Writes a dated snapshot of one Sentinel workspace: settings, connectors, tables, export rules, analytics and
    automation rules, role assignments, and six queries (config/calls.json). Reads only. With -FixturePath it
    reads files and connects to nothing. Workbook Ch 01.
.EXAMPLE
    ./Export-SnSnapshot.ps1 -SettingsPath tests/fixtures/settings.october.json -FixturePath tests/fixtures/workspace-october -OutputPath out/snapshot -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/snapshot',
    [string]$FixturePath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
$runner = if ($FixturePath) { New-SnFixtureRunner -Path $FixturePath } else { New-SnLiveRunner -Settings $s }
Export-SnSnapshot -Settings $s -Runner $runner -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
