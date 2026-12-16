#Requires -Version 7.1
<#
.SYNOPSIS
    The runbook's preflight for test or production: settings and inputs, the Az modules, the
    app-only certificate, the output folder and, for production, the test stage's go/no-go. Exits 1 on a
    failure. Workbook Ch 09.
.EXAMPLE
    ./deploy/Test-SnPreflight.ps1 -SettingsPath <settings-file> -OutputPath out/preflight
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/preflight',
    [string]$TestEvidencePath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '../powershell/SentinelOps/SentinelOps.psm1') -Force
$s = Read-SnSettings -Path $SettingsPath
$p = @{}; if ($TestEvidencePath) { $p.TestEvidencePath = $TestEvidencePath }
$r = Test-SnPreflight -Settings $s -OutputPath $OutputPath -AsOf $AsOf @p
$r | Show-SnResult
if ($r.Result -ne 'Pass') { exit 1 }
