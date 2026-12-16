#Requires -Version 7.1
<#
.SYNOPSIS
    The runbook's preflight for test or production: settings and inputs, the Microsoft Graph modules, the
    app-only certificate, the output folder and, for production, the test stage's go/no-go. Exits 1 on a
    failure. Workbook Ch 09.
.EXAMPLE
    ./deploy/Test-TsPreflight.ps1 -SettingsPath <settings-file> -OutputPath out/preflight
#>
param(
    [Parameter(Mandatory)][string]$SettingsPath,
    [string]$OutputPath = 'out/preflight',
    [string]$TestEvidencePath,
    [string]$AsOf = ([DateTime]::UtcNow.ToString('o'))
)
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '../powershell/ToolSelection/ToolSelection.psm1') -Force
$s = Read-TsSettings -Path $SettingsPath
$p = @{}; if ($TestEvidencePath) { $p.TestEvidencePath = $TestEvidencePath }
$r = Test-TsPreflight -Settings $s -OutputPath $OutputPath -AsOf $AsOf @p
$r | Show-TsResult
if ($r.Result -ne 'Pass') { exit 1 }
