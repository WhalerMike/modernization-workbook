# Lab tools

The commands the developer workbooks' labs share, so each lab calls one documented command instead of
copying the same block. The module is `powershell/FmwLabTools`, PowerShell 7.1 or later. It ships beside the
kit in each kit zip whose labs use it (Privileged Access, Non-Person Identity, HR-Driven Identity,
Attribute-Driven Migration and Provider Notices), so a lab imports it from the kit's folder:

```powershell
Import-Module ../lab-tools/powershell/FmwLabTools/FmwLabTools.psd1
```

| Command | What it does |
|---|---|
| `New-FmwLabApp` | Lab 2, in a test tenant: registers a single-tenant app with a self-signed certificate (never a secret), creates its service principal and, with `-Permission`, grants it Microsoft Graph application permissions. Prints the app ID and thumbprint the lab's sign-in step uses. |
| `Grant-FmwGraphPermission` | Lab 2, in a test tenant: grants Microsoft Graph application permissions to a service principal, each as an app role assignment (the grant and its admin consent). Grants nothing if a name isn't a Graph application permission. |
| `Invoke-FmwLabTest` | Lab 1: runs Pester tests quietly and prints `PassedCount`, `FailedCount` and `NotRunCount`. |

`New-FmwLabApp` and `Grant-FmwGraphPermission` write to the tenant you're signed in to: use a test tenant,
never production. They use your `Connect-MgGraph` session and refuse one that isn't the worldwide service
(`-Environment Global`), which GCC Moderate uses. They follow Microsoft Learn's
[Create a self-signed public certificate to authenticate your application](https://learn.microsoft.com/entra/identity-platform/howto-create-self-signed-certificate)
and [Grant or revoke API permissions programmatically](https://learn.microsoft.com/graph/permissions-grant-via-msgraph).

`Get-Help <command> -Full` shows each command's help; the workbook's Command Reference lists them with the
labs that use them.

## Tests

```powershell
Invoke-Pester -Path tests
```

Microsoft Graph and the certificate store are mocked: no test reaches a tenant or writes a certificate.
