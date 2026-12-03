#Requires -Version 7.1
<#
.SYNOPSIS
    The commands the developer workbooks' labs share: register a lab app with a certificate and grant it
    Microsoft Graph application permissions (Lab 2, in a test tenant), and print a Pester run's counts
    (Lab 1, on the fixtures).

.DESCRIPTION
    New-FmwLabApp and Grant-FmwGraphPermission write to the tenant you are signed in to: run them only in a
    test tenant, never production. They use the Microsoft Graph PowerShell session you opened with
    Connect-MgGraph, and refuse one that isn't the worldwide service (-Environment Global), which GCC
    Moderate uses. Invoke-FmwLabTest only runs Pester.

    Microsoft Learn: "Register an application with the Microsoft identity platform", "Create a self-signed
    public certificate to authenticate your application", and "Grant or revoke API permissions
    programmatically" (an application permission granted as an app role assignment, which takes the place
    of the consent prompt).

    Needs Microsoft.Graph.Applications for the Graph commands; Invoke-FmwLabTest needs only Pester 5.
#>

Set-StrictMode -Version Latest

# Microsoft Graph's own service principal: the appId is the same in every tenant.
$script:GraphAppId = '00000003-0000-0000-c000-000000000000'

function Assert-FmwLabGraphSession {
    # The Graph session the lab opened: there must be one, and on the worldwide service (GCC Moderate's).
    $ctx = Get-MgContext
    if (-not $ctx) {
        throw "No Microsoft Graph session. Sign in first: Connect-MgGraph -Environment Global -TenantId <tenant-id> -Scopes 'Application.ReadWrite.All', 'AppRoleAssignment.ReadWrite.All'"
    }
    if ([string]$ctx.Environment -ne 'Global') {
        throw "The Graph session is in the '$($ctx.Environment)' environment. GCC Moderate uses the worldwide service: sign in again with Connect-MgGraph -Environment Global."
    }
}

function Resolve-FmwGraphAppRole {
    # Each permission's application app role on Microsoft Graph's service principal ($null when Graph
    # has no application permission of that name, such as a delegated-only scope).
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$AppRoles, [Parameter(Mandatory)][string[]]$Permission)
    foreach ($p in $Permission) {
        $role = @($AppRoles | Where-Object { $_.Value -eq $p -and @($_.AllowedMemberTypes) -contains 'Application' }) | Select-Object -First 1
        [pscustomobject]@{ Permission = $p; AppRoleId = if ($role) { [string]$role.Id } else { $null } }
    }
}

function Grant-FmwGraphPermission {
    <#
    .SYNOPSIS
        Grants Microsoft Graph application permissions to a service principal, each as an app role
        assignment (the grant and its admin consent). Run it only in a test tenant.
    .DESCRIPTION
        Looks up each permission among Graph's application app roles, and grants nothing if one isn't
        there (with -SkipUnavailable, it warns and grants the rest). A permission the service principal
        already holds is left as it is. Needs a Graph session on the worldwide service, signed in with
        AppRoleAssignment.ReadWrite.All and Application.Read.All (or Application.ReadWrite.All), as a
        Privileged Role Administrator: Learn's least-privileged role for granting application permissions.
        Returns one row per permission: Permission, AppRoleId and Status (granted, already granted or
        not an application permission).
    .EXAMPLE
        Grant-FmwGraphPermission -ServicePrincipalId $lab.ServicePrincipalId -Permission 'AuditLog.Read.All', 'Directory.Read.All'

        Grants the two permissions to the app New-FmwLabApp registered.
    .EXAMPLE
        Grant-FmwGraphPermission -ServicePrincipalId (Get-MgServicePrincipal -Filter "appId eq '<app-id>'").Id -Permission 'Policy.Read.All'

        Grants a permission to an app registered earlier, by its application (client) ID.
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory)][string]$ServicePrincipalId,
        [Parameter(Mandatory)][string[]]$Permission,
        [switch]$SkipUnavailable
    )
    Assert-FmwLabGraphSession
    $graph = Get-MgServicePrincipal -Filter "appId eq '$script:GraphAppId'"
    if (-not $graph) { throw "Microsoft Graph's service principal ($script:GraphAppId) wasn't found in this tenant." }
    $roles = @(Resolve-FmwGraphAppRole -AppRoles @($graph.AppRoles) -Permission $Permission)
    $missing = @($roles | Where-Object { -not $_.AppRoleId })
    if ($missing -and -not $SkipUnavailable) {
        throw "Not Microsoft Graph application permissions, so nothing was granted: $(@($missing.Permission) -join ', ')"
    }
    $held = @(Get-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $ServicePrincipalId -All |
            Where-Object { $_.ResourceId -eq $graph.Id } | ForEach-Object { [string]$_.AppRoleId })
    foreach ($r in $roles) {
        if (-not $r.AppRoleId) {
            Write-Warning "$($r.Permission) has no application permission; the check that needs it can't run app-only."
            [pscustomobject]@{ Permission = $r.Permission; AppRoleId = $null; Status = 'not an application permission' }
            continue
        }
        if ($held -contains $r.AppRoleId) {
            [pscustomobject]@{ Permission = $r.Permission; AppRoleId = $r.AppRoleId; Status = 'already granted' }
            continue
        }
        if ($PSCmdlet.ShouldProcess($ServicePrincipalId, "Grant Microsoft Graph application permission $($r.Permission)")) {
            $null = New-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $ServicePrincipalId -PrincipalId $ServicePrincipalId -ResourceId $graph.Id -AppRoleId $r.AppRoleId
            [pscustomobject]@{ Permission = $r.Permission; AppRoleId = $r.AppRoleId; Status = 'granted' }
        }
    }
}

function New-FmwLabApp {
    <#
    .SYNOPSIS
        Registers a lab app in a test tenant with a certificate credential (never a secret), creates its
        service principal, and grants it Microsoft Graph application permissions. Run it only in a test tenant.
    .DESCRIPTION
        Makes a self-signed certificate, valid -ValidDays days (30 by default), in your own certificate
        store (Cert:\CurrentUser\My), with a private key that can't be exported; registers a single-tenant
        app named -Name with the certificate's public key; creates its service principal; and, with
        -Permission, waits -WaitSeconds (15 by default) for the new service principal to replicate, then
        grants each permission with Grant-FmwGraphPermission. Needs a Graph session on the worldwide service,
        signed in with Application.ReadWrite.All (and AppRoleAssignment.ReadWrite.All to grant). Returns
        App, AppId, AppObjectId, ServicePrincipalId, Thumbprint, NotAfter and Permissions: the AppId and
        Thumbprint are the <app-id> and <thumbprint> the lab's sign-in step uses.
    .EXAMPLE
        $lab = New-FmwLabApp -Name 'pa-lab-inventory-reader' -Permission 'RoleManagement.Read.Directory', 'User.ReadBasic.All'
        $lab | Format-List

        Registers the app, grants the two permissions, and prints the values the lab's sign-in step needs.
    .EXAMPLE
        New-FmwLabApp -Name 'npi-lab-reader' -ValidDays 90 | Format-List

        Registers the app with a 90-day certificate and grants nothing yet.
    #>
    [CmdletBinding(SupportsShouldProcess)]
    param(
        [Parameter(Mandatory)][ValidateNotNullOrEmpty()][string]$Name,
        [string[]]$Permission,
        [ValidateRange(1, 365)][int]$ValidDays = 30,
        [ValidateRange(0, 300)][int]$WaitSeconds = 15
    )
    Assert-FmwLabGraphSession
    if (-not $PSCmdlet.ShouldProcess($Name, 'Register a lab app with a certificate credential and create its service principal')) { return }
    $cert = New-SelfSignedCertificate -Subject "CN=$Name" -CertStoreLocation 'Cert:\CurrentUser\My' -KeyExportPolicy NonExportable `
        -KeySpec Signature -KeyAlgorithm RSA -KeyLength 2048 -HashAlgorithm SHA256 -NotAfter (Get-Date).AddDays($ValidDays)
    $app = New-MgApplication -DisplayName $Name -SignInAudience AzureADMyOrg `
        -KeyCredentials @(@{ Type = 'AsymmetricX509Cert'; Usage = 'Verify'; Key = $cert.RawData; DisplayName = "CN=$Name" })
    $sp = New-MgServicePrincipal -AppId $app.AppId
    if ($Permission) {
        if ($WaitSeconds) { Start-Sleep -Seconds $WaitSeconds }
        $null = Grant-FmwGraphPermission -ServicePrincipalId $sp.Id -Permission $Permission
    }
    [pscustomobject]@{
        App                = $Name
        AppId              = $app.AppId
        AppObjectId        = $app.Id
        ServicePrincipalId = $sp.Id
        Thumbprint         = $cert.Thumbprint
        NotAfter           = $cert.NotAfter
        Permissions        = @($Permission) -join ', '
    }
}

function Invoke-FmwLabTest {
    <#
    .SYNOPSIS
        Runs Pester tests quietly and prints the run's PassedCount, FailedCount and NotRunCount: the
        summary line every lab's test step reads.
    .DESCRIPTION
        The same as Invoke-Pester -Path <path> [-FullNameFilter <filter>] -Output None -PassThru |
        Select-Object PassedCount, FailedCount, NotRunCount. NotRunCount is the tests the filter leaves
        out, or that a test skips. Needs Pester 5.
    .EXAMPLE
        Invoke-FmwLabTest -Path tests/NpiMatrix.Tests.ps1 -FullNameFilter '*Chapter 03*'

        Runs the Chapter 03 tests and prints their counts.
    .EXAMPLE
        Invoke-FmwLabTest -Path deploy/tests

        Runs every test in the folder.
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string[]]$Path,
        [string[]]$FullNameFilter
    )
    $p = @{ Path = $Path; Output = 'None'; PassThru = $true }
    if ($FullNameFilter) { $p.FullNameFilter = $FullNameFilter }
    # Run Pester in the caller's session state, not this module's: test files that import a kit module would
    # otherwise import it here, out of reach of closures (GetNewClosure) that resolve commands globally.
    $run = $PSCmdlet.SessionState.InvokeCommand.InvokeScript($PSCmdlet.SessionState, [scriptblock]::Create('param($q) Invoke-Pester @q'), @($p)) |
        Select-Object -Last 1
    [pscustomobject]@{ PassedCount = $run.PassedCount; FailedCount = $run.FailedCount; NotRunCount = $run.NotRunCount }
}

Export-ModuleMember -Function New-FmwLabApp, Grant-FmwGraphPermission, Invoke-FmwLabTest
