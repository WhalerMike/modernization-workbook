# Chapter 01: the snapshot (licenses and FedRAMP listings) and the tool register.

function New-TsLiveRunner {
    <#
    .SYNOPSIS
        The live reads: the tenant's licenses with Get-MgSubscribedSku, after checking that the Microsoft Graph
        session is in the settings' tenant, and the public FedRAMP Marketplace data.
    .EXAMPLE
        New-TsLiveRunner -Settings $s
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    $tenant = "$($Settings.tenantId)"
    @{
        Mode = 'Live'
        Licenses = {
            $ctx = Get-MgContext
            if (-not $ctx) { throw "No Microsoft Graph session. Run: Connect-MgGraph -Environment Global -TenantId $tenant -Scopes LicenseAssignment.Read.All" }
            if ("$($ctx.Environment)" -ne 'Global') { throw "The Graph session is in '$($ctx.Environment)', not 'Global'." }
            if ("$($ctx.TenantId)" -ne $tenant) { throw 'The Graph session is in a different tenant from the one the settings name.' }
            Get-MgSubscribedSku -All
        }.GetNewClosure()
        Marketplace = { Invoke-RestMethod -Uri 'https://www.fedramp.gov/marketplace/products.json' }
    }
}

function New-TsFixtureRunner {
    <#
    .SYNOPSIS
        The same reads from a folder of files: licenses.json and marketplace.json. Connects to nothing.
    .EXAMPLE
        New-TsFixtureRunner -Path tests/fixtures/tenant
    #>
    param([Parameter(Mandatory)][string]$Path)
    $licenses = ConvertTo-TsList (Read-TsJson -Path (Join-Path $Path 'licenses.json'))
    $marketplace = Read-TsJson -Path (Join-Path $Path 'marketplace.json')
    @{ Mode = 'Fixture'; Licenses = { $licenses }.GetNewClosure(); Marketplace = { $marketplace }.GetNewClosure() }
}

function Export-TsSnapshot {
    <#
    .SYNOPSIS
        Writes a dated snapshot: licenses.json (each license with its units and service plans) and fedramp.json
        (the Marketplace listing of every candidate that names a FedRAMP ID). These are the kit's only reads of
        a tenant or of the internet.
    .EXAMPLE
        Export-TsSnapshot -Settings $s -Runner (New-TsFixtureRunner -Path tests/fixtures/tenant) -OutputPath out/snapshot -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][hashtable]$Runner, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $wanted = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name candidates) | ForEach-Object { "$($_.fedrampId)".Trim() } | Where-Object { $_ } | Sort-Object -Unique)
    $skus = @(& $Runner.Licenses)
    $mkt = & $Runner.Marketplace
    $all = @(Get-TsV (Get-TsV $mkt 'data') 'Products')
    if (-not $all.Count -or $null -eq $all[0]) { throw 'The FedRAMP Marketplace data has no Products list. Its format may have changed: check the page by hand.' }
    $out = New-TsRunFolder -OutputPath $OutputPath
    $lic = @($skus | ForEach-Object {
            $sku = $_; $units = Get-TsV $sku 'PrepaidUnits'
            [ordered]@{
                sku = "$(Get-TsV $sku 'SkuPartNumber')"; status = "$(Get-TsV $sku 'CapabilityStatus')"
                enabled = [int](Get-TsV $units 'Enabled'); assigned = [int](Get-TsV $sku 'ConsumedUnits')
                plans = @((ConvertTo-TsList (Get-TsV $sku 'ServicePlans')) | ForEach-Object { [ordered]@{ name = "$(Get-TsV $_ 'ServicePlanName')"; status = "$(Get-TsV $_ 'ProvisioningStatus')" } } | Sort-Object { $_.name })
            }
        } | Sort-Object { $_.sku })
    Write-TsJson -Path (Join-Path $out 'licenses.json') -Value $lic
    $found = @($all | Where-Object { "$(Get-TsV $_ 'fedramp_id')" -in $wanted } | ForEach-Object {
            [ordered]@{ id = "$(Get-TsV $_ 'fedramp_id')"; offering = "$(Get-TsV $_ 'cloud_service_offering')"; status = "$(Get-TsV $_ 'status')"; class = "$(Get-TsV $_ 'cert_class')" }
        } | Sort-Object { $_.id })
    $changed = Get-TsV (Get-TsV $mkt 'meta') 'last_change'
    Write-TsJson -Path (Join-Path $out 'fedramp.json') -Value ([ordered]@{
            source = 'https://www.fedramp.gov/marketplace/products.json'; readOn = (ConvertTo-TsUtc $AsOf)
            dataChanged = $(if ($changed) { ConvertTo-TsUtc $changed } else { '' }); searched = $wanted; listings = $found
        })
    $rows = @(
        New-TsCheck -Id 'EX-01' -Status $(if ($lic.Count) { 'Pass' } else { 'Fail' }) -Subject 'Licenses' -Detail "$($lic.Count) license(s) read"
        New-TsCheck -Id 'EX-02' -Status $(if ($found.Count -eq $wanted.Count) { 'Pass' } else { 'Warn' }) -Subject 'FedRAMP listings' -Detail "$($found.Count) of $($wanted.Count) candidate ID(s) found"
    )
    Complete-TsRun -Task export -Rows $rows -OutputPath $out -AsOf $AsOf -Settings $Settings -Mode $Runner.Mode
}

function Read-TsSnapshot {
    <#
    .SYNOPSIS
        Reads a snapshot folder after checking its files against its manifest: licenses and fedramp.
    .EXAMPLE
        (Read-TsSnapshot -Path out/snapshot).licenses.Count
    #>
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Container)) { throw "Snapshot folder not found: $Path" }
    $t = Test-TsRunFolder -Path $Path
    if (-not $t.Ok) { throw "The snapshot doesn't match its manifest: $($t.Detail)" }
    @{ licenses = (ConvertTo-TsList (Read-TsJson -Path (Join-Path $Path 'licenses.json'))); fedramp = (Read-TsJson -Path (Join-Path $Path 'fedramp.json')) }
}

function Get-TsOwnedPlan {
    <#
    .SYNOPSIS
        The service plans in config/functions.json that the tenant's licenses include and have provisioned, one
        row per function, plan and license. Provisioned doesn't mean configured or used.
    .EXAMPLE
        Get-TsOwnedPlan -Licenses (Read-TsSnapshot -Path out/snapshot).licenses
    #>
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Licenses)
    foreach ($f in Get-TsFunction) {
        foreach ($p in @($f.plans)) {
            foreach ($l in $Licenses) {
                if ("$($l.status)" -notin 'Enabled', 'Warning' -or [int]$l.enabled -le 0) { continue }
                if (@($l.plans | Where-Object { $_.name -eq $p.plan -and $_.status -eq 'Success' }).Count) {
                    [pscustomobject][ordered]@{ Function = $f.id; Plan = $p.plan; PlanName = $p.name; License = $l.sku; Enabled = [int]$l.enabled; Assigned = [int]$l.assigned; Unassigned = [int]$l.enabled - [int]$l.assigned }
                }
            }
        }
    }
}

function Get-TsToolPlan {
    <#
    .SYNOPSIS
        The service plans the register's rows name in servicePlans (separated by ';').
    .EXAMPLE
        Get-TsToolPlan -Tools (Read-TsCsv tests/fixtures/case/tools.csv)
    #>
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Tools)
    @($Tools | ForEach-Object { "$($_.servicePlans)" -split ';' } | ForEach-Object { $_.Trim() } | Where-Object { $_ } | Sort-Object -Unique)
}

function Invoke-TsInventory {
    <#
    .SYNOPSIS
        The tool register (inputs.tools) against the tenant's licenses. Marks each function 'one tool',
        'overlap', 'owned but off' or 'nothing'; fails a tool with no owner or renewal date, and an owned plan
        that isn't in the register. Writes results.csv, functions.csv and owned-plans.csv.
    .EXAMPLE
        Invoke-TsInventory -Settings $s -SnapshotPath out/snapshot -OutputPath out/inventory -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-TsSnapshot -Path $SnapshotPath
    $tools = @(Read-TsCsv -Path (Get-TsInput -Settings $Settings -Name tools))
    $owned = @(Get-TsOwnedPlan -Licenses $snap.licenses)
    $now = Get-TsDate $AsOf
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new(); $marks = [Collections.Generic.List[object]]::new()
    $known = @(Get-TsFunction | ForEach-Object id); $n = 0
    foreach ($f in Get-TsFunction) {
        $n++
        $mine = @($tools | Where-Object { $_.function -eq $f.id })
        $active = @($mine | Where-Object { $_.status -eq 'active' })
        $plans = @($owned | Where-Object Function -EQ $f.id | ForEach-Object Plan | Sort-Object -Unique)
        # An active tool that uses any of the function's plans is the owned tool in use, so Plan 1 beside
        # Plan 2 of one product isn't a second tool.
        $inUse = @(Get-TsToolPlan -Tools $active).Count -gt 0
        $mark = if ($active.Count -ge 2) { 'overlap' } elseif ($plans.Count -and -not $inUse) { 'owned but off' } elseif ($active.Count) { 'one tool' } else { 'nothing' }
        $names = @($active | ForEach-Object tool) -join ' and '
        $detail = switch ($mark) {
            'overlap' { "$names are active" }
            'owned but off' { $(if ($active.Count) { "$names is active; " } else { '' }) + "the licenses also include $($plans -join ', ')" }
            'one tool' { $names }
            'nothing' { 'no active tool in the register' }
        }
        $rows.Add((New-TsCheck -Id ('FN-{0:d2}' -f $n) -Status $(if ($mark -eq 'one tool') { 'Pass' } else { 'Warn' }) -Subject $f.name -Detail "${mark}: $detail"))
        $marks.Add([pscustomobject][ordered]@{ Function = $f.id; Mark = $mark; ActiveTools = $names; OwnedPlans = ($plans -join ' ') })
        $listed = @(Get-TsToolPlan -Tools $mine)
        $unlisted = @($plans | Where-Object { $_ -notin $listed })
        if ($unlisted.Count) { $rows.Add((New-TsCheck -Id ('PL-{0:d2}' -f $n) -Status Fail -Subject $f.name -Detail "owned and not in the register: $($unlisted -join ', ')")) }
    }
    $n = 0
    foreach ($t in $tools) {
        $n++; $bad = @(); $warn = @()
        if ("$($t.function)" -notin $known) { $bad += "function '$($t.function)' isn't in config/functions.json" }
        if ("$($t.status)" -notin 'active', 'off', 'retired') { $bad += "status '$($t.status)' isn't active, off or retired" }
        if (-not "$($t.owner)".Trim()) { $bad += 'no owner' }
        if (-not "$($t.renewal)".Trim()) { $bad += 'no renewal date' }
        else {
            $notice = if ("$($t.noticeBy)".Trim()) { Get-TsDate $t.noticeBy } else { Get-TsDate $t.renewal }
            $days = [int]($notice.Date - $now.Date).TotalDays
            if ($days -lt 0) { $warn += "the notice date passed $(-$days) day(s) ago" } elseif ($days -le [int]$Settings.renewalWarnDays) { $warn += "$days day(s) to the notice date" }
        }
        $rows.Add((New-TsCheck -Id ('TL-{0:d2}' -f $n) -Status $(if ($bad.Count) { 'Fail' } elseif ($warn.Count) { 'Warn' } else { 'Pass' }) -Subject $t.tool -Detail $(if ($bad.Count + $warn.Count) { ($bad + $warn) -join '; ' } else { "owner $($t.owner); renews $($t.renewal)" })))
    }
    Write-TsCsv -Path (Join-Path $out 'functions.csv') -Rows $marks.ToArray() -Columns Function, Mark, ActiveTools, OwnedPlans
    Write-TsCsv -Path (Join-Path $out 'owned-plans.csv') -Rows $owned -Columns Function, Plan, PlanName, License, Enabled, Assigned, Unassigned
    Complete-TsRun -Task inventory -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
