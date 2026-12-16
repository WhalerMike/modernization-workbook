# Chapter 01: the snapshot (every read the kit makes) and the workspace inventory.

function Get-SnWorkspacePath {
    <#
    .SYNOPSIS
        The workspace's Azure Resource Manager path, from the settings.
    .EXAMPLE
        Get-SnWorkspacePath -Settings $s
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    "/subscriptions/$($Settings.subscriptionId)/resourceGroups/$($Settings.resourceGroup)/providers/Microsoft.OperationalInsights/workspaces/$($Settings.workspaceName)"
}

function New-SnLiveRunner {
    <#
    .SYNOPSIS
        The live reads. Checks that the Azure session is in AzureCloud and in the settings' tenant and
        subscription, then makes each call in config/calls.json: a GET with Invoke-AzRestMethod, following
        nextLink, or a query with Invoke-AzOperationalInsightsQuery.
    .EXAMPLE
        New-SnLiveRunner -Settings $s
    #>
    param([Parameter(Mandatory)][hashtable]$Settings)
    $state = @{ workspaceId = '' }
    $path = Get-SnWorkspacePath -Settings $Settings
    $tenant = "$($Settings.tenantId)"; $sub = "$($Settings.subscriptionId)"
    @{
        Mode = 'Live'
        Read = {
            param($Call, $Query)
            $ctx = Get-AzContext
            if (-not $ctx) { throw "No Azure session. Run: Connect-AzAccount -Environment AzureCloud -Tenant $tenant -Subscription $sub" }
            if ("$($ctx.Environment)" -ne 'AzureCloud') { throw "The Azure session is in '$($ctx.Environment)', not 'AzureCloud'." }
            if ("$($ctx.Tenant.Id)" -ne $tenant) { throw 'The Azure session is in a different tenant from the one the settings name.' }
            if ("$($ctx.Subscription.Id)" -ne $sub) { throw 'The Azure session is in a different subscription from the one the settings name.' }
            if ($Call.kind -eq 'kql') {
                if (-not $state.workspaceId) { throw 'The workspace has to be read before a query can run.' }
                return @((Invoke-AzOperationalInsightsQuery -WorkspaceId $state.workspaceId -Query $Query).Results)
            }
            $next = "$($Call.path)".Replace('{workspace}', $path) + "?api-version=$($Call.apiVersion)"
            $items = while ($next) {
                $r = Invoke-AzRestMethod -Method GET -Path $next
                if ([int]$r.StatusCode -ne 200) { throw "Read '$($Call.id)' returned HTTP $($r.StatusCode)." }
                $body = ConvertFrom-SnJsonText -Text $r.Content
                if (Get-SnV $Call 'single') { $state.workspaceId = "$(Get-SnV (Get-SnV $body 'properties') 'customerId')"; $body; break }
                @(Get-SnV $body 'value')
                $link = "$(Get-SnV $body 'nextLink')"
                $next = if ($link) { ([uri]$link).PathAndQuery } else { '' }
            }
            @($items)
        }.GetNewClosure()
    }
}

function New-SnFixtureRunner {
    <#
    .SYNOPSIS
        The same reads from a folder of files, one <call id>.json per read, each a list. Connects to nothing.
        A missing file for an optional read acts like a read that failed.
    .EXAMPLE
        New-SnFixtureRunner -Path tests/fixtures/workspace-december
    #>
    param([Parameter(Mandatory)][string]$Path)
    $root = (Resolve-Path -LiteralPath $Path).Path
    @{ Mode = 'Fixture'; Read = { param($Call, $Query) $f = Join-Path $root "$($Call.id).json"; if (-not (Test-Path -LiteralPath $f)) { throw "The fixture has no $($Call.id).json" }; $list = ConvertTo-SnList (Read-SnJson -Path $f); $list }.GetNewClosure() }
}

function Get-SnQuery {
    <#
    .SYNOPSIS
        A query file's text with {tables} replaced by the register's table names. A name that isn't a plain
        table name throws, so nothing from a CSV can change the query.
    .EXAMPLE
        Get-SnQuery -Call $call -Tables SigninLogs, AuditLogs
    #>
    param([Parameter(Mandatory)][hashtable]$Call, [string[]]$Tables = @())
    $text = [IO.File]::ReadAllText((Join-Path $script:KitRoot $Call.queryFile))
    if (-not $text.Contains('union withsource = TableName isfuzzy = true {tables}')) { return $text }
    foreach ($t in $Tables) { if ($t -notmatch '^[A-Za-z_][A-Za-z0-9_]*$') { throw "'$t' in the source register isn't a table name." } }
    if (-not $Tables.Count) { throw 'The source register names no table.' }
    $text.Replace('isfuzzy = true {tables}', 'isfuzzy = true ' + ($Tables -join ', '))
}

function Export-SnSnapshot {
    <#
    .SYNOPSIS
        Writes a dated snapshot: one JSON file per read in config/calls.json. These are the kit's only reads
        of Azure. An optional read that fails is kept as {"available": false} with the reason.
    .EXAMPLE
        Export-SnSnapshot -Settings $s -Runner (New-SnFixtureRunner -Path tests/fixtures/workspace-december) -OutputPath out/snapshot -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][hashtable]$Runner, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $tables = @(Get-SnRegister -Settings $Settings | ForEach-Object Table | Where-Object { $_ } | Sort-Object -Unique)
    $data = [ordered]@{}; $rows = [Collections.Generic.List[object]]::new(); $n = 0
    foreach ($c in (Read-SnJson -Path (Join-Path $script:ConfigRoot 'calls.json')).calls) {
        $n++; $id = 'EX-{0:d2}' -f $n
        $query = if ($c.kind -eq 'kql') { Get-SnQuery -Call $c -Tables $tables } else { '' }
        try {
            $items = @(& $Runner.Read $c $query)
            $data[$c.id] = [ordered]@{ available = $true; items = $items }
            $rows.Add((New-SnCheck -Id $id -Status Pass -Subject $c.id -Detail "$($items.Count) read"))
        } catch {
            if (-not (Get-SnV $c 'optional')) { throw }
            $data[$c.id] = [ordered]@{ available = $false; reason = $_.Exception.Message; items = @() }
            $rows.Add((New-SnCheck -Id $id -Status Warn -Subject $c.id -Detail "not available; needs $($c.needs)"))
        }
    }
    $out = New-SnRunFolder -OutputPath $OutputPath
    foreach ($k in $data.Keys) { Write-SnJson -Path (Join-Path $out "$k.json") -Value $data[$k] }
    Complete-SnRun -Task export -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -Mode $Runner.Mode
}

function Read-SnSnapshot {
    <#
    .SYNOPSIS
        Reads a snapshot folder after checking its files against its manifest: one entry per read, with
        available and items, and asOf, the time it was taken.
    .EXAMPLE
        (Read-SnSnapshot -Path out/snapshot).rules.items.Count
    #>
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path -PathType Container)) { throw "Snapshot folder not found: $Path" }
    $t = Test-SnRunFolder -Path $Path
    if (-not $t.Ok) { throw "The snapshot doesn't match its manifest: $($t.Detail)" }
    $s = @{ asOf = "$($t.Manifest.asOf)" }
    foreach ($f in $t.Manifest.files.Keys) { if ($f -like '*.json') { $s[[IO.Path]::GetFileNameWithoutExtension($f)] = Read-SnJson -Path (Join-Path $Path $f) } }
    $s
}

function Get-SnExplanation {
    <#
    .SYNOPSIS
        The agency's written reasons (inputs.explanations), as a map from item to its row. An expired reason,
        one past its reviewBy date, is left out.
    .EXAMPLE
        Get-SnExplanation -Settings $s -AsOf 2026-12-16
    #>
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$AsOf)
    $map = @{}
    if (-not (Test-SnInput -Settings $Settings -Name explanations)) { return $map }
    foreach ($r in Read-SnCsv -Path $Settings.inputs.explanations) {
        if (-not "$($r.item)".Trim() -or -not "$($r.reason)".Trim()) { continue }
        if ("$($r.reviewBy)".Trim() -and (Get-SnDate $r.reviewBy) -lt (Get-SnDate $AsOf).Date) { continue }
        $map["$($r.item)".Trim()] = $r
    }
    $map
}

function Invoke-SnInventory {
    <#
    .SYNOPSIS
        What the workspace holds: its settings (WS), connectors (CN), every table that receives data (TB),
        every rule marked library, template, built-in or unknown (RL), and who can change it (AC). Fails a
        table nobody registered or explained, an unknown rule, and a role that can change the workspace and
        isn't on the access list. Writes tables.csv, rules.csv and access.csv.
    .EXAMPLE
        Invoke-SnInventory -Settings $s -SnapshotPath out/snapshot -OutputPath out/inventory -AsOf 2026-12-16T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $snap = Read-SnSnapshot -Path $SnapshotPath
    $why = Get-SnExplanation -Settings $Settings -AsOf $AsOf
    $rows = [Collections.Generic.List[object]]::new()
    $add = { param($Id, $Status, $Subject, $Detail) $rows.Add((New-SnCheck -Id $Id -Status $Status -Subject $Subject -Detail $Detail)) }
    $ws = @($snap.workspace.items)[0]; $p = Get-SnV $ws 'properties'
    $on = @($snap.onboarding.items | Where-Object { $_.name -eq 'default' })
    & $add 'WS-01' $(if ($on.Count) { 'Pass' } else { 'Fail' }) 'Sentinel' $(if ($on.Count) { 'on in this workspace' } else { 'not on in this workspace' })
    $open = "$(Get-SnV $p 'publicNetworkAccessForQuery')" -ne 'Disabled'
    & $add 'WS-02' $(if ($open) { 'Pass' } else { 'Warn' }) 'Query access' $(if ($open) { 'not limited to private endpoints' } else { 'private endpoints only: the Defender portal can''t read this workspace (Chapter 07)' })
    $cmk = $on.Count -and [bool](Get-SnV (Get-SnV $on[0] 'properties') 'customerManagedKey')
    & $add 'WS-03' $(if ($cmk) { 'Warn' } else { 'Pass' }) 'Customer-managed key' $(if ($cmk) { 'in use: alerts and incidents in the Defender portal won''t use it (Chapter 07)' } else { 'not in use' })
    $cap = ConvertTo-SnNumber (Get-SnV (Get-SnV $p 'workspaceCapping') 'dailyQuotaGb')
    $capped = $null -ne $cap -and $cap -gt 0
    & $add 'WS-04' $(if ($capped) { 'Fail' } else { 'Pass' }) 'Daily cap' $(if ($capped) { "$(Format-SnNumber $cap) GB a day: collection of billable logs stops when it is reached" } else { 'none' })
    $kinds = @($snap.connectors.items | ForEach-Object { "$($_.kind)" } | Sort-Object -Unique)
    & $add 'CN-01' 'Info' 'Connectors' $(if ($kinds.Count) { "$(@($snap.connectors.items).Count) listed: $($kinds -join ', ')" } else { 'none listed' })

    $known = @(Get-SnRegister -Settings $Settings | ForEach-Object Table)
    $tables = @($snap.usage.items | Sort-Object { -[double](ConvertTo-SnNumber $_.TotalGB) }, { "$($_.DataType)" } | ForEach-Object {
            $t = "$($_.DataType)"
            [pscustomobject][ordered]@{ Table = $t; TotalGB = "$($_.TotalGB)"; BillableGB = "$($_.BillableGB)"; Explained = $(if ($t -in $known) { 'register' } elseif ($why.Contains($t)) { $why[$t].reason } else { '' }) }
        })
    $n = 0
    foreach ($t in $tables) {
        $n++
        & $add ('TB-{0:d2}' -f $n) $(if ($t.Explained) { 'Pass' } else { 'Fail' }) $t.Table $(if ($t.Explained -eq 'register') { 'on the source register' } elseif ($t.Explained) { $t.Explained } else { "$($t.TotalGB) GB in 31 days, and nobody has explained it" })
    }
    $lib = @(Get-SnLibrary -Settings $Settings); $n = 0
    $marks = @($snap.rules.items | Sort-Object { "$(Get-SnV $_.properties 'displayName')" } | ForEach-Object {
            $q = $_.properties; $name = "$($_.name)"
            $mark = if ($name -in @($lib | ForEach-Object name)) { 'library' } elseif ("$($_.kind)" -in $script:BuiltInKinds) { 'built-in' } elseif ("$(Get-SnV $q 'alertRuleTemplateName')") { 'template' } else { 'unknown' }
            [pscustomobject][ordered]@{ Rule = "$(Get-SnV $q 'displayName')"; Name = $name; Kind = "$($_.kind)"; Enabled = "$(Get-SnV $q 'enabled')"; Mark = $mark }
        })
    foreach ($m in $marks) {
        $n++
        & $add ('RL-{0:d2}' -f $n) $(switch ($m.Mark) { 'unknown' { 'Fail' } 'template' { 'Warn' } default { 'Pass' } }) $m.Rule $(switch ($m.Mark) { 'unknown' { 'unknown: not in the library and made from no template' } 'template' { 'template: made from Microsoft''s template and not in the library' } 'built-in' { "built-in: $($m.Kind)" } default { 'library' } })
    }
    $cfg = Read-SnJson -Path (Join-Path $script:ConfigRoot 'roles.json')
    $change = @{}; $read = @{}
    foreach ($r in $cfg.change) { $change["$($r[0])"] = "$($r[1])" }
    foreach ($r in $cfg.read) { $read["$($r[0])"] = "$($r[1])" }
    $allowed = @(if (Test-SnInput -Settings $Settings -Name access) { Read-SnCsv -Path $Settings.inputs.access })
    $n = 0
    $who = @(foreach ($a in ($snap.access.items | Sort-Object { "$(Get-SnV $_.properties 'principalId')" }, { "$(Get-SnV $_.properties 'roleDefinitionId')" })) {
            $n++
            $pid2 = "$(Get-SnV $a.properties 'principalId')"; $rid = ("$(Get-SnV $a.properties 'roleDefinitionId')" -split '/')[-1]
            $role = if ($change.Contains($rid)) { $change[$rid] } elseif ($read.Contains($rid)) { $read[$rid] } else { "role $rid" }
            $entry = @($allowed | Where-Object { $_.principalId -eq $pid2 -and $_.role -eq $role }) | Select-Object -First 1
            $name = if ($entry) { "$($entry.who)" } else { "principal $pid2" }
            $can = if ($change.Contains($rid)) { 'change' } elseif ($read.Contains($rid)) { 'read' } else { 'unknown' }
            $status = if ($entry -and "$($entry.reason)".Trim()) { 'Pass' } elseif ($can -eq 'read') { 'Warn' } else { 'Fail' }
            & $add ('AC-{0:d2}' -f $n) $status $name $(if ($status -eq 'Pass') { "${role}: $($entry.reason)" } else { "$role, can $(if ($can -eq 'unknown') { 'do what its definition says' } else { $can }), and isn't on the access list with a reason" })
            [pscustomobject][ordered]@{ Who = $name; PrincipalId = $pid2; Role = $role; Can = $can; Reason = $(if ($entry) { "$($entry.reason)" } else { '' }) }
        })
    $out = New-SnRunFolder -OutputPath $OutputPath
    Write-SnCsv -Path (Join-Path $out 'tables.csv') -Rows $tables -Columns Table, TotalGB, BillableGB, Explained
    Write-SnCsv -Path (Join-Path $out 'rules.csv') -Rows $marks -Columns Rule, Name, Kind, Enabled, Mark
    Write-SnCsv -Path (Join-Path $out 'access.csv') -Rows $who -Columns Who, PrincipalId, Role, Can, Reason
    Complete-SnRun -Task inventory -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
