# The lab tools, with Microsoft Graph, the certificate store and Pester's own runner mocked: no test
# reaches a tenant or writes a certificate.
#
# Microsoft Graph PowerShell usually isn't installed where the tests run (and New-SelfSignedCertificate is
# Windows-only), and Pester can only mock a command that exists, so stubs are defined first. Every stub
# throws if it's called unmocked.

BeforeAll {
    $stubBody = {
        [CmdletBinding()]
        param($Filter, $ServicePrincipalId, $PrincipalId, $ResourceId, $AppRoleId, [switch]$All, $AppId, $DisplayName,
            $SignInAudience, $KeyCredentials, $Subject, $CertStoreLocation, $KeyExportPolicy, $KeySpec, $KeyAlgorithm,
            $KeyLength, $HashAlgorithm, $NotAfter)
        throw "Stub $($MyInvocation.MyCommand.Name) was called without a mock."
    }
    foreach ($n in 'Get-MgContext', 'Get-MgServicePrincipal', 'Get-MgServicePrincipalAppRoleAssignment',
        'New-MgServicePrincipalAppRoleAssignment', 'New-MgApplication', 'New-MgServicePrincipal', 'New-SelfSignedCertificate') {
        if (-not (Get-Command -Name $n -ErrorAction SilentlyContinue)) { Set-Item -Path "function:global:$n" -Value $stubBody }
    }
    $script:ModuleDir = Join-Path (Join-Path (Join-Path (Split-Path -Parent $PSScriptRoot) 'powershell') 'FmwLabTools') ''
    Import-Module (Join-Path $script:ModuleDir 'FmwLabTools.psd1') -Force

    $script:GraphSp = [pscustomobject]@{
        Id       = 'graph-sp-object-id'
        AppRoles = @(
            [pscustomobject]@{ Id = 'role-audit'; Value = 'AuditLog.Read.All'; AllowedMemberTypes = @('Application') }
            [pscustomobject]@{ Id = 'role-dir'; Value = 'Directory.Read.All'; AllowedMemberTypes = @('Application') }
            # Delegated-only scopes aren't app roles; a user-only app role mustn't be granted to an app.
            [pscustomobject]@{ Id = 'role-user-only'; Value = 'Example.UserOnly'; AllowedMemberTypes = @('User') }
        )
    }
}

Describe 'The Graph session' {
    It 'refuses to run with no Graph session' {
        Mock -ModuleName FmwLabTools Get-MgContext { $null }
        { New-FmwLabApp -Name 'lab-app' } | Should -Throw '*No Microsoft Graph session*'
        { Grant-FmwGraphPermission -ServicePrincipalId 'sp' -Permission 'AuditLog.Read.All' } | Should -Throw '*No Microsoft Graph session*'
    }
    It 'refuses a session that is not the worldwide service, which GCC Moderate uses' {
        Mock -ModuleName FmwLabTools Get-MgContext { [pscustomobject]@{ Environment = 'USGov' } }
        Mock -ModuleName FmwLabTools New-MgApplication { throw 'must not be called' }
        { New-FmwLabApp -Name 'lab-app' } | Should -Throw '*-Environment Global*'
        Should -Invoke -ModuleName FmwLabTools New-MgApplication -Times 0 -Exactly
    }
}

Describe 'Grant-FmwGraphPermission' {
    BeforeEach {
        Mock -ModuleName FmwLabTools Get-MgContext { [pscustomobject]@{ Environment = 'Global' } }
        Mock -ModuleName FmwLabTools Get-MgServicePrincipal { $script:GraphSp } -ParameterFilter { $Filter -eq "appId eq '00000003-0000-0000-c000-000000000000'" }
        Mock -ModuleName FmwLabTools Get-MgServicePrincipalAppRoleAssignment { }
        Mock -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment { [pscustomobject]@{ Id = 'assignment' } }
    }

    It 'grants each application permission to the service principal, on Graph' {
        $rows = Grant-FmwGraphPermission -ServicePrincipalId 'sp-1' -Permission 'AuditLog.Read.All', 'Directory.Read.All'
        @($rows.Status) | Should -Be @('granted', 'granted')
        @($rows.AppRoleId) | Should -Be @('role-audit', 'role-dir')
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment -Times 2 -Exactly -ParameterFilter {
            $ServicePrincipalId -eq 'sp-1' -and $PrincipalId -eq 'sp-1' -and $ResourceId -eq 'graph-sp-object-id'
        }
    }
    It 'grants nothing when a permission is not a Graph application permission' {
        { Grant-FmwGraphPermission -ServicePrincipalId 'sp-1' -Permission 'AuditLog.Read.All', 'Example.UserOnly', 'No.Such.Permission' } |
            Should -Throw '*nothing was granted: Example.UserOnly, No.Such.Permission*'
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment -Times 0 -Exactly
    }
    It 'with -SkipUnavailable, warns and grants the rest' {
        $rows = Grant-FmwGraphPermission -ServicePrincipalId 'sp-1' -Permission 'Example.UserOnly', 'Directory.Read.All' -SkipUnavailable -WarningVariable w -WarningAction SilentlyContinue
        @($rows.Status) | Should -Be @('not an application permission', 'granted')
        "$w" | Should -BeLike '*Example.UserOnly*'
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment -Times 1 -Exactly -ParameterFilter { $AppRoleId -eq 'role-dir' }
    }
    It 'leaves a permission the service principal already holds as it is' {
        Mock -ModuleName FmwLabTools Get-MgServicePrincipalAppRoleAssignment {
            [pscustomobject]@{ ResourceId = 'graph-sp-object-id'; AppRoleId = 'role-audit' }
            [pscustomobject]@{ ResourceId = 'some-other-api'; AppRoleId = 'role-dir' }
        }
        $rows = Grant-FmwGraphPermission -ServicePrincipalId 'sp-1' -Permission 'AuditLog.Read.All', 'Directory.Read.All'
        @($rows.Status) | Should -Be @('already granted', 'granted')
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment -Times 1 -Exactly -ParameterFilter { $AppRoleId -eq 'role-dir' }
    }
    It 'with -WhatIf, grants nothing' {
        Grant-FmwGraphPermission -ServicePrincipalId 'sp-1' -Permission 'AuditLog.Read.All' -WhatIf
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipalAppRoleAssignment -Times 0 -Exactly
    }
}

Describe 'New-FmwLabApp' {
    BeforeEach {
        Mock -ModuleName FmwLabTools Get-MgContext { [pscustomobject]@{ Environment = 'Global' } }
        Mock -ModuleName FmwLabTools New-SelfSignedCertificate {
            [pscustomobject]@{ Thumbprint = 'THUMBPRINT'; RawData = [byte[]](1, 2, 3); NotAfter = $NotAfter }
        }
        Mock -ModuleName FmwLabTools New-MgApplication { [pscustomobject]@{ Id = 'app-object-id'; AppId = 'app-client-id' } }
        Mock -ModuleName FmwLabTools New-MgServicePrincipal { [pscustomobject]@{ Id = 'sp-object-id' } }
        Mock -ModuleName FmwLabTools Start-Sleep { }
        Mock -ModuleName FmwLabTools Grant-FmwGraphPermission { }
    }

    It 'makes a non-exportable signing certificate in the user''s own store, valid 30 days by default' {
        $lab = New-FmwLabApp -Name 'pa-lab-reader'
        Should -Invoke -ModuleName FmwLabTools New-SelfSignedCertificate -Times 1 -Exactly -ParameterFilter {
            $Subject -eq 'CN=pa-lab-reader' -and $CertStoreLocation -eq 'Cert:\CurrentUser\My' -and "$KeyExportPolicy" -eq 'NonExportable' -and
            "$KeySpec" -eq 'Signature' -and ([datetime]$NotAfter -gt (Get-Date).AddDays(29.9)) -and ([datetime]$NotAfter -lt (Get-Date).AddDays(30.1))
        }
        $lab.Thumbprint | Should -Be 'THUMBPRINT'
    }
    It 'takes -ValidDays' {
        $null = New-FmwLabApp -Name 'npi-lab-reader' -ValidDays 90
        Should -Invoke -ModuleName FmwLabTools New-SelfSignedCertificate -Times 1 -Exactly -ParameterFilter { $NotAfter -gt (Get-Date).AddDays(89) }
    }
    It 'registers a single-tenant app with the certificate''s public key, never a secret, and its service principal' {
        $lab = New-FmwLabApp -Name 'pa-lab-reader'
        Should -Invoke -ModuleName FmwLabTools New-MgApplication -Times 1 -Exactly -ParameterFilter {
            $DisplayName -eq 'pa-lab-reader' -and $SignInAudience -eq 'AzureADMyOrg' -and
            $KeyCredentials[0].Type -eq 'AsymmetricX509Cert' -and $KeyCredentials[0].Usage -eq 'Verify' -and $null -ne $KeyCredentials[0].Key
        }
        Should -Invoke -ModuleName FmwLabTools New-MgServicePrincipal -Times 1 -Exactly -ParameterFilter { $AppId -eq 'app-client-id' }
        $lab.AppId | Should -Be 'app-client-id'
        $lab.AppObjectId | Should -Be 'app-object-id'
        $lab.ServicePrincipalId | Should -Be 'sp-object-id'
        $lab.Permissions | Should -Be ''
        Should -Invoke -ModuleName FmwLabTools Grant-FmwGraphPermission -Times 0 -Exactly
    }
    It 'with -Permission, waits for the service principal, then grants them' {
        $lab = New-FmwLabApp -Name 'pa-lab-reader' -Permission 'AuditLog.Read.All', 'Directory.Read.All'
        Should -Invoke -ModuleName FmwLabTools Start-Sleep -Times 1 -Exactly -ParameterFilter { $Seconds -eq 15 }
        Should -Invoke -ModuleName FmwLabTools Grant-FmwGraphPermission -Times 1 -Exactly -ParameterFilter {
            $ServicePrincipalId -eq 'sp-object-id' -and ($Permission -join ',') -eq 'AuditLog.Read.All,Directory.Read.All'
        }
        $lab.Permissions | Should -Be 'AuditLog.Read.All, Directory.Read.All'
    }
    It 'with -WhatIf, creates nothing' {
        New-FmwLabApp -Name 'pa-lab-reader' -WhatIf
        Should -Invoke -ModuleName FmwLabTools New-SelfSignedCertificate -Times 0 -Exactly
        Should -Invoke -ModuleName FmwLabTools New-MgApplication -Times 0 -Exactly
    }
}

Describe 'Invoke-FmwLabTest' {
    # Invoke-FmwLabTest runs Pester in its caller's session state, so Invoke-Pester is mocked here, not in the module.
    It 'runs Pester quietly and returns the three counts' {
        Mock Invoke-Pester { [pscustomobject]@{ PassedCount = 12; FailedCount = 0; NotRunCount = 31; TotalCount = 43 } }
        $r = Invoke-FmwLabTest -Path tests/NpiMatrix.Tests.ps1 -FullNameFilter '*Chapter 03*'
        @($r.PSObject.Properties.Name) | Should -Be @('PassedCount', 'FailedCount', 'NotRunCount')
        $r.PassedCount | Should -Be 12
        $r.NotRunCount | Should -Be 31
        Should -Invoke Invoke-Pester -Times 1 -Exactly -ParameterFilter {
            $Output -eq 'None' -and $PassThru -and ($Path -join ',') -eq 'tests/NpiMatrix.Tests.ps1' -and ($FullNameFilter -join ',') -eq '*Chapter 03*'
        }
    }
    It 'passes no filter when none is given' {
        Mock Invoke-Pester { [pscustomobject]@{ PassedCount = 25; FailedCount = 0; NotRunCount = 0 } }
        $null = Invoke-FmwLabTest -Path deploy/tests
        Should -Invoke Invoke-Pester -Times 1 -Exactly -ParameterFilter { -not $FullNameFilter }
    }
}

Describe 'The module' {
    It 'exports the three lab commands and declares PowerShell 7.1' {
        $m = Get-Module FmwLabTools
        @($m.ExportedFunctions.Keys | Sort-Object) | Should -Be @('Grant-FmwGraphPermission', 'Invoke-FmwLabTest', 'New-FmwLabApp')
        (Get-Content -Raw (Join-Path $script:ModuleDir 'FmwLabTools.psm1')) | Should -Match '(?m)^#Requires -Version 7\.1'
    }
    It 'names only the worldwide Graph environment: GCC Moderate, no government cloud' {
        $src = Get-Content -Raw (Join-Path $script:ModuleDir 'FmwLabTools.psm1')
        $src | Should -Not -Match 'USGov|China|AzureUSGovernment|graph\.microsoft\.us|dod-graph'
    }
}
