#Requires -Version 7.1
<#
.SYNOPSIS
    Checks the source register: complete rows, the retention floors, the rule library, and the M-26-14 baseline
    activities. Reads no workspace. Writes results.csv, register.csv and activities.csv. Workbook Ch 02.
.EXAMPLE
    ./Invoke-SnRegister.ps1 -SettingsPath tests/fixtures/settings.draft.json -OutputPath out/register -AsOf 2026-10-05T12:00:00Z
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/register',
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
Invoke-SnRegister -Settings $s -OutputPath $OutputPath -AsOf $AsOf | Show-SnResult
