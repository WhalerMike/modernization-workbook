@{
    RootModule           = 'FmwLabTools.psm1'
    ModuleVersion        = '0.1.0'
    GUID                 = '8d2f6b0e-3c1a-4e7b-9f45-6a0c2d9e1b73'
    Author               = 'Federal Modernization Workbook'
    Description          = 'The commands the developer workbooks'' labs share: register a lab app with a certificate and grant it Microsoft Graph application permissions in a test tenant, and print a Pester run''s counts.'
    PowerShellVersion    = '7.1'
    CompatiblePSEditions = @('Core')
    FunctionsToExport    = @('New-FmwLabApp', 'Grant-FmwGraphPermission', 'Invoke-FmwLabTest')
    CmdletsToExport      = @()
    VariablesToExport    = @()
    AliasesToExport      = @()
}
