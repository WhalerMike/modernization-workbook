#Requires -Version 7.1
<#
    NpiCore: the shared reader for the developer workbook "Building Non-Person Identity".

    One cloud table with no default, a declared call list (config/calls.json) with the
    least-privileged permission, Azure role or Active Directory right for each call, a reader that
    sends only declared GETs and runs only declared Get-AD* cmdlets, a fake Graph, Resource Manager
    and Active Directory served from a fixture, and a run manifest with a SHA-256 per file and the
    tenant ID. Writes live in NpiOwnership's separate writer, never here.

    Illustrative: tested against fixtures and fakes, not against a production tenant or domain.
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:ConfigRoot = Join-Path $PSScriptRoot '../../config'

# ----------------------------------------------------------------------------- clouds

# Case-sensitive on purpose: 'GCC' or 'Global' isn't a name this module knows, so it throws.
$script:Clouds = [hashtable]::new([StringComparer]::Ordinal)
$script:CloudRows = @{
    # Microsoft 365 GCC (Moderate) uses the worldwide endpoints; in this estate Azure is commercial.
    global  = @{ Name = 'global'; Graph = 'https://graph.microsoft.com'; Arm = 'https://management.azure.com'; Login = 'https://login.microsoftonline.com'; GraphEnvironment = 'Global'; AzureEnvironment = 'AzureCloud' }
    gcc     = @{ Name = 'gcc'; Graph = 'https://graph.microsoft.com'; Arm = 'https://management.azure.com'; Login = 'https://login.microsoftonline.com'; GraphEnvironment = 'Global'; AzureEnvironment = 'AzureCloud' }
}
foreach ($k in $script:CloudRows.Keys) { $script:Clouds[$k] = $script:CloudRows[$k] }

function Get-NpiCloud {
    <#
    .SYNOPSIS
        Endpoints for global or gcc. Any other name throws: there is no default.
        Returns an object with the Graph, Resource Manager and sign-in URLs and the Graph and Azure
        environment names for that cloud.
    .EXAMPLE
        # The hosts for Microsoft 365 GCC (Moderate), which uses the worldwide endpoints.
        Get-NpiCloud -Cloud gcc
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Cloud)
    if (-not $script:Clouds.ContainsKey($Cloud)) { throw "Unknown cloud '$Cloud'. Use global or gcc." }
    [pscustomobject]$script:Clouds[$Cloud]
}

# ----------------------------------------------------------------------------- the call list

function Get-NpiCallList {
    <#
    .SYNOPSIS
        Reads the declared call list (config/calls.json unless -Path names another file) and returns
        it as a hashtable with its calls and tasks.
    .EXAMPLE
        # The ID of every declared call.
        (Get-NpiCallList).calls | ForEach-Object { $_.id }
    #>
    [CmdletBinding()]
    param([string]$Path = (Join-Path $script:ConfigRoot 'calls.json'))
    Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json -AsHashtable
}

function Get-NpiCall {
    <#
    .SYNOPSIS
        The declared calls, optionally for one task or one id.
        Returns an array of call entries from config/calls.json.
    .EXAMPLE
        # The calls the inventory task may send.
        Get-NpiCall -Task inventory
    #>
    [CmdletBinding()]
    param([string]$Task, [string]$Id)
    $calls = @((Get-NpiCallList).calls)
    if ($Task) { $calls = @($calls | Where-Object { $_.tasks -contains $Task }) }
    if ($Id) { $calls = @($calls | Where-Object { $_.id -eq $Id }) }
    , $calls
}

function Get-NpiTask {
    <#
    .SYNOPSIS
        A task's declaration from calls.json: mode, permissions, Azure roles, AD rights.
        Throws for a task the call list doesn't declare.
    .EXAMPLE
        # 'read' or 'write'.
        (Get-NpiTask -Task inventory).mode
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Task)
    $t = (Get-NpiCallList).tasks
    if (-not $t.ContainsKey($Task)) { throw "Unknown task '$Task'." }
    $t[$Task]
}

function Get-NpiRequiredPermission {
    <#
    .SYNOPSIS
        The union of a task's calls: Graph permissions, Azure roles and Active Directory rights.
        Returns an object with Task, GraphPermissions, AzureRoles, AdRights and Methods.
    .EXAMPLE
        # What to grant the inventory task's identity before a live run.
        Get-NpiRequiredPermission -Task inventory
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Task)
    $null = Get-NpiTask -Task $Task
    $calls = Get-NpiCall -Task $Task
    [pscustomobject]@{
        Task             = $Task
        GraphPermissions = @($calls | Where-Object api -EQ 'graph' | ForEach-Object { $_.permissions } | Sort-Object -Unique)
        AzureRoles       = @($calls | Where-Object api -EQ 'arm' | ForEach-Object { $_.azureRole } | Sort-Object -Unique)
        AdRights         = @($calls | Where-Object api -EQ 'ad' | ForEach-Object { $_.adRight } | Sort-Object -Unique)
        Methods          = @($calls | ForEach-Object { $_.method } | Sort-Object -Unique)
    }
}

# ----------------------------------------------------------------------------- the reader

function New-NpiReader {
    <#
    .SYNOPSIS
        A read-only client for one read task in one cloud. -Invoke is { param($Method, $Uri, $Body, $Headers) }
        and returns the parsed JSON body as a hashtable; -AdInvoke is { param($Cmdlet, [hashtable]$Params) }
        and returns Active Directory objects. A write task can't have a reader.
    .EXAMPLE
        # A reader for the inventory task against the fictional estate, with the fake Graph and AD.
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke -AdInvoke $ad.Invoke
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$Cloud,
        [Parameter(Mandatory)][string]$Task,
        [scriptblock]$Invoke,
        [scriptblock]$AdInvoke
    )
    $decl = Get-NpiTask -Task $Task
    if ($decl.mode -ne 'read') { throw "Task '$Task' writes; use New-NpiWriter in NpiOwnership, never a reader." }
    [pscustomobject]@{
        Cloud    = Get-NpiCloud -Cloud $Cloud
        Task     = $Task
        Calls    = Get-NpiCall -Task $Task
        Invoke   = $Invoke
        AdInvoke = $AdInvoke
        Evidence = [Collections.Generic.List[object]]::new()
    }
}

function Resolve-NpiUri {
    <#
    .SYNOPSIS
        Builds the full URL for one declared Graph or Resource Manager call on the reader's cloud and
        returns @{ Call; Uri; Host }. Throws for an undeclared call, a method not in -AllowedMethods
        (GET by default), an Active Directory call or an unbound placeholder.
    .EXAMPLE
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke -AdInvoke $ad.Invoke
        # https://graph.microsoft.com/v1.0/applications/0a000000-0000-4000-8000-000000000001/owners
        (Resolve-NpiUri -Reader $reader -CallId 'graph-application-owners' -Bind @{ id = '0a000000-0000-4000-8000-000000000001' }).Uri
    #>

    # Build the URL for a declared call; refuse an undeclared call, a non-GET, or an unbound placeholder.
    param($Reader, [string]$CallId, [hashtable]$Bind = @{}, [string]$Query, [string[]]$AllowedMethods = @('GET'))
    $call = $Reader.Calls | Where-Object { $_.id -eq $CallId }
    if (-not $call) { throw "Undeclared call '$CallId' for task '$($Reader.Task)'; add it to config/calls.json with its permission." }
    if ($call.method -notin $AllowedMethods) { throw "Refusing $($call.method) for '$CallId': not allowed here." }
    if ($call.api -eq 'ad') { throw "'$CallId' is an Active Directory call; use Invoke-NpiAdRead." }
    $path = $call.path
    foreach ($k in $Bind.Keys) { $path = $path.Replace("{$k}", [string]$Bind[$k]) }
    if ($path -match '\{[A-Za-z]+\}') { throw "Unbound placeholder in $path" }
    if ($call.api -eq 'graph') {
        $uri = "$($Reader.Cloud.Graph)/$($call.version)$path"
        if ($Query) { $uri += "?$Query" }
        $hostName = $Reader.Cloud.Graph
    } else {
        $uri = "$($Reader.Cloud.Arm)$path`?api-version=$($call.apiVersion)"
        if ($Query) { $uri += "&$Query" }
        $hostName = $Reader.Cloud.Arm
    }
    [pscustomobject]@{ Call = $call; Uri = $uri; Host = $hostName }
}

function Assert-NpiHost {
    <#
    .SYNOPSIS
        Throws unless -Uri starts with -ExpectedHost and a slash, so a token (or a next link) never goes
        to another host. Returns nothing when the host matches.
    .EXAMPLE
        # Passes: the URL is on the cloud's own Graph host.
        Assert-NpiHost -Uri 'https://graph.microsoft.com/v1.0/applications' -ExpectedHost 'https://graph.microsoft.com'
    #>
    param([string]$Uri, [string]$ExpectedHost)
    if (-not $Uri.StartsWith("$ExpectedHost/", [StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to send the token to $Uri`: not $ExpectedHost"
    }
}

function Invoke-NpiList {
    <#
    .SYNOPSIS
        GET a declared collection and follow every page (@odata.nextLink for Graph, nextLink for
        Resource Manager), only on the cloud's own host. Records each request in the evidence.
    .EXAMPLE
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke -AdInvoke $ad.Invoke
        # Every application, all pages, with only the properties the register needs.
        Invoke-NpiList -Reader $reader -CallId 'graph-applications' -Query '$select=id,appId,displayName'
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)]$Reader,
        [Parameter(Mandatory)][string]$CallId,
        [hashtable]$Bind = @{},
        [string]$Query,
        [hashtable]$Headers
    )
    $r = Resolve-NpiUri -Reader $Reader -CallId $CallId -Bind $Bind -Query $Query
    $items = [Collections.Generic.List[object]]::new()
    $uri = $r.Uri
    while ($uri) {
        Assert-NpiHost -Uri $uri -ExpectedHost $r.Host
        $Reader.Evidence.Add([pscustomobject]@{ Call = $CallId; Method = 'GET'; Target = $uri; At = [DateTime]::UtcNow.ToString('o') })
        $body = & $Reader.Invoke 'GET' $uri $null $Headers
        if ($null -eq $body) { throw "No response for $uri" }
        if ($body.ContainsKey('value')) { foreach ($v in @($body['value'])) { $items.Add($v) } }
        else { $items.Add($body) }
        $uri = if ($body.ContainsKey('@odata.nextLink')) { $body['@odata.nextLink'] } elseif ($body.ContainsKey('nextLink')) { $body['nextLink'] } else { $null }
    }
    $items.ToArray()
}

function Invoke-NpiGetOne {
    <#
    .SYNOPSIS
        GETs one declared object on the cloud's own host, records the request in the reader's
        evidence, and returns the parsed body. It doesn't follow next links.
    .EXAMPLE
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke -AdInvoke $ad.Invoke
        # Microsoft Graph's own service principal, for its app role IDs.
        Invoke-NpiGetOne -Reader $reader -CallId 'graph-resource-sp' -Bind @{ appId = '00000003-0000-0000-c000-000000000000' } -Query '$select=id,appId,appRoles'
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)]$Reader, [Parameter(Mandatory)][string]$CallId, [hashtable]$Bind = @{}, [string]$Query)
    $r = Resolve-NpiUri -Reader $Reader -CallId $CallId -Bind $Bind -Query $Query
    Assert-NpiHost -Uri $r.Uri -ExpectedHost $r.Host
    $Reader.Evidence.Add([pscustomobject]@{ Call = $CallId; Method = 'GET'; Target = $r.Uri; At = [DateTime]::UtcNow.ToString('o') })
    & $Reader.Invoke 'GET' $r.Uri $null $null
}

function Invoke-NpiAdRead {
    <#
    .SYNOPSIS
        Run a declared Active Directory read. The cmdlet comes from the call list, never from the
        caller, and must be a Get-AD* cmdlet; the parameters are recorded in the evidence.
    .EXAMPLE
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke -AdInvoke $ad.Invoke
        # Every group managed service account, through the declared Get-ADServiceAccount call.
        Invoke-NpiAdRead -Reader $reader -CallId 'ad-managed-service-accounts' -Params @{ Filter = '*' }
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)]$Reader, [Parameter(Mandatory)][string]$CallId, [hashtable]$Params = @{})
    $call = $Reader.Calls | Where-Object { $_.id -eq $CallId }
    if (-not $call) { throw "Undeclared call '$CallId' for task '$($Reader.Task)'; add it to config/calls.json with its right." }
    if ($call.api -ne 'ad' -or $call.method -ne 'READ' -or $call.cmdlet -notmatch '^Get-AD[A-Za-z]+$') { throw "Refusing '$CallId': only declared Get-AD* reads run here." }
    if (-not $Reader.AdInvoke) { throw 'No Active Directory invoker: pass -AdInvoke, or skip the AD reads.' }
    $shown = ($Params.Keys | Sort-Object | ForEach-Object { "-$_ $(@($Params[$_]) -join ',')" }) -join ' '
    $Reader.Evidence.Add([pscustomobject]@{ Call = $CallId; Method = 'READ'; Target = "$($call.cmdlet) $shown".Trim(); At = [DateTime]::UtcNow.ToString('o') })
    @(& $Reader.AdInvoke $call.cmdlet $Params)
}

# ----------------------------------------------------------------------------- live invokers

function New-NpiLiveInvoker {
    <#
    .SYNOPSIS
        The live invoker: Graph through Invoke-MgGraphRequest, Resource Manager through
        Invoke-AzRestMethod. It refuses to start if either session is in another cloud, or signed in
        to a tenant other than -TenantId. -AllowWrite is for NpiOwnership's writer only.
    .EXAMPLE
        # After Connect-MgGraph and Connect-AzAccount to the same GCC tenant.
        $invoke = New-NpiLiveInvoker -Cloud gcc -TenantId c0ffee00-0000-4000-8000-000000000001
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $invoke
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Cloud, [Parameter(Mandatory)][string]$TenantId, [switch]$SkipAzure, [switch]$AllowWrite)
    $c = Get-NpiCloud -Cloud $Cloud
    if (-not $script:NpiProgress.Explicit) { $script:NpiProgress.Quiet = $false }
    $mg = Get-MgContext
    if (-not $mg) { throw 'Not signed in to Microsoft Graph.' }
    if ($mg.Environment -ne $c.GraphEnvironment) { throw "Graph session is in '$($mg.Environment)', not '$($c.GraphEnvironment)'." }
    if ($mg.TenantId -ne $TenantId) { throw "Graph session is signed in to tenant '$($mg.TenantId)', not '$TenantId'." }
    if (-not $SkipAzure) {
        $az = Get-AzContext
        if (-not $az) { throw 'Not signed in to Azure.' }
        if ($az.Environment.Name -ne $c.AzureEnvironment) { throw "Azure session is in '$($az.Environment.Name)', not '$($c.AzureEnvironment)'." }
        if ($az.Tenant.Id -ne $TenantId) { throw "Azure session is signed in to tenant '$($az.Tenant.Id)', not '$TenantId'." }
    }
    $graph = $c.Graph
    $write = [bool]$AllowWrite
    {
        param($Method, $Uri, $Body, $Headers)
        if ($Method -ne 'GET' -and -not $write) { throw "Refusing $Method" }
        if ($Uri.StartsWith("$graph/")) {
            $p = @{ Method = $Method; Uri = $Uri; OutputType = 'Hashtable' }
            if ($Headers) { $p.Headers = $Headers }
            if ($null -ne $Body) { $p.Body = ($Body | ConvertTo-Json -Depth 10 -Compress); $p.ContentType = 'application/json' }
            $resp = Invoke-MgGraphRequest @p
            if ($null -eq $resp) { @{} } else { $resp }
        } else {
            if ($Method -ne 'GET') { throw "Refusing $Method to Resource Manager" }
            # Resource Manager throttles with 429; retried with backoff, as are 5xx answers.
            $resp = Invoke-NpiRetry -Activity "GET $Uri" -ScriptBlock {
                $x = Invoke-AzRestMethod -Method GET -Uri $Uri
                if ($x.StatusCode -eq 429 -or $x.StatusCode -ge 500) { throw "Resource Manager returned $($x.StatusCode) for $Uri" }
                $x
            }
            if ($resp.StatusCode -ge 400) { throw "Resource Manager returned $($resp.StatusCode) for $Uri" }
            $resp.Content | ConvertFrom-Json -AsHashtable -Depth 50
        }
    }.GetNewClosure()
}

function Test-NpiTransientError {
    <#
    .SYNOPSIS
        True for an error worth retrying: an ADWS or LDAP timeout, a busy or unavailable server,
        an expired enumeration context, HTTP 429 or a 5xx. Decided by exception type and LDAP
        result code first (51 busy, 52 unavailable, 81 server down, 85 timeout), which don't
        depend on the operating system's language, then by English message text.
    .EXAMPLE
        Test-NpiTransientError ([TimeoutException]::new('The operation has timed out'))
    #>
    param([Parameter(Mandatory)]$ErrorRecord)
    $e = if ($ErrorRecord -is [Management.Automation.ErrorRecord]) { $ErrorRecord.Exception } else { $ErrorRecord }
    while ($e) {
        $type = $e.GetType().FullName
        if ($type -match 'ADServerDownException|TimeoutException|CommunicationException|EndpointNotFoundException|ServerTooBusyException|SocketException|HttpRequestException') { return $true }
        $code = $e.PSObject.Properties['ErrorCode']
        if ($code -and $type -match 'ADException|LdapException|DirectoryServicesCOMException' -and [int]$code.Value -in 51, 52, 81, 85) { return $true }
        if ($e.Message -match '(?i)time ?out|timed out|server is busy|unavailable|unable to contact the server|enumeration context|operation was aborted|connection was closed|server is not operational|\b(429|500|502|503|504)\b|too many requests') { return $true }
        $e = $e.InnerException
    }
    $false
}

function Invoke-NpiRetry {
    <#
    .SYNOPSIS
        Runs a read; on a transient error waits base, 2x, 4x... seconds plus jitter and runs it
        again, up to -MaxRetries more times. Anything else is thrown at once.
    .EXAMPLE
        Invoke-NpiRetry -Activity 'Get-ADUser service accounts' -ScriptBlock { Get-ADUser -LDAPFilter '(servicePrincipalName=*)' -ResultPageSize 256 }
    #>
    param([Parameter(Mandatory)][string]$Activity, [Parameter(Mandatory)][scriptblock]$ScriptBlock, [int]$MaxRetries = 4, [double]$BaseSeconds = 5)
    $attempt = 0
    while ($true) {
        $attempt++
        try { return & $ScriptBlock }
        catch {
            if ($attempt -gt $MaxRetries -or -not (Test-NpiTransientError $_)) { throw }
            $delay = [Math]::Min(300, $BaseSeconds * [Math]::Pow(2, $attempt - 1)) + (Get-Random -Minimum 0.0 -Maximum ([Math]::Max(0.001, $BaseSeconds / 2)))
            Write-Warning ("{0}: attempt {1} of {2} failed ({3}); retrying in {4:N0}s" -f $Activity, $attempt, ($MaxRetries + 1), $_.Exception.Message, $delay)
            Start-Sleep -Milliseconds ([int]($delay * 1000))
        }
    }
}

# Off until a live invoker is made (New-NpiLiveInvoker, New-NpiLiveAdInvoker), so fixture runs
# and their lab output stay as they are; Set-NpiProgressPreference decides it outright.
$script:NpiProgress = @{ Quiet = $true; HeartbeatSeconds = 30; Explicit = $false }

function Set-NpiProgressPreference {
    <#
    .SYNOPSIS
        -Quiet turns off the progress bar and heartbeat lines for unattended runs.
    .EXAMPLE
        Set-NpiProgressPreference -Quiet
    #>
    param([switch]$Quiet, [int]$HeartbeatSeconds = 30)
    $script:NpiProgress = @{ Quiet = [bool]$Quiet; HeartbeatSeconds = $HeartbeatSeconds; Explicit = $true }
}

function Write-NpiProgress {
    <#
    .SYNOPSIS
        Progress for a long loop: Write-Progress with the count, the percentage and the time
        left at most once a second, a heartbeat line every HeartbeatSeconds, and with
        -Completed a summary line (count and duration). Pass the same hashtable each time.
    .EXAMPLE
        $t = @{ Activity = 'App registrations'; Total = 2 }
        Write-NpiProgress -Tracker $t; Write-NpiProgress -Tracker $t; Write-NpiProgress -Tracker $t -Completed
    #>
    param([Parameter(Mandatory)][hashtable]$Tracker, [switch]$Completed)
    if (-not $Tracker.ContainsKey('Watch')) { $Tracker.Watch = [Diagnostics.Stopwatch]::StartNew(); $Tracker.Count = 0; $Tracker.LastDraw = -1.0; $Tracker.LastBeat = 0.0 }
    $q = $script:NpiProgress
    $secs = $Tracker.Watch.Elapsed.TotalSeconds
    if ($Completed) {
        if (-not $q.Quiet) { Write-Progress -Activity $Tracker.Activity -Completed; Write-Host ('{0}: {1:N0} in {2:hh\:mm\:ss}' -f $Tracker.Activity, $Tracker.Count, $Tracker.Watch.Elapsed) }
        return
    }
    $Tracker.Count++
    $total = [int]$Tracker.Total
    $pct = if ($total -gt 0) { [Math]::Min(100, [int](100 * $Tracker.Count / $total)) } else { -1 }
    $left = if ($pct -gt 0 -and $Tracker.Count -gt 0) { [int]($secs * ($total - $Tracker.Count) / $Tracker.Count) } else { -1 }
    if (-not $q.Quiet -and ($secs - $Tracker.LastDraw) -ge 1) {
        $Tracker.LastDraw = $secs
        Write-Progress -Activity $Tracker.Activity -Status ('{0:N0} of {1:N0}' -f $Tracker.Count, $total) -PercentComplete ([Math]::Max(0, $pct)) -SecondsRemaining $left
    }
    if (-not $q.Quiet -and ($secs - $Tracker.LastBeat) -ge $q.HeartbeatSeconds) {
        $Tracker.LastBeat = $secs
        Write-Host ('{0} {1}: {2:N0} of {3:N0} ({4}%), about {5:N0}s left' -f [DateTime]::UtcNow.ToString('HH:mm:ssZ'), $Tracker.Activity, $Tracker.Count, $total, $pct, $left)
    }
}

function New-NpiLiveAdInvoker {
    <#
    .SYNOPSIS
        The live Active Directory invoker. It runs only the Get-AD* cmdlets the call list declares
        (and Disable-ADAccount when -AllowWrite), against -Server, with the ActiveDirectory module.
    .EXAMPLE
        # Read-only AD reads against the domain, for the inventory task.
        $adInvoke = New-NpiLiveAdInvoker -Server corp.contoso.example
        $reader = New-NpiReader -Cloud gcc -Task inventory -AdInvoke $adInvoke
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Server, [switch]$AllowWrite)
    Import-Module ActiveDirectory -ErrorAction Stop
    if (-not $script:NpiProgress.Explicit) { $script:NpiProgress.Quiet = $false }
    $allowed = @('Get-ADUser', 'Get-ADServiceAccount')
    if ($AllowWrite) { $allowed += 'Disable-ADAccount' }
    $srv = $Server
    {
        param($Cmdlet, [hashtable]$Params)
        if ($Cmdlet -notin $allowed) { throw "Refusing $Cmdlet" }
        $p = @{} + $Params; $p.Server = $srv
        if ($Cmdlet -like 'Get-*' -and -not $p.ContainsKey('Identity')) {
            # Searches are paged and retried on ADWS or LDAP timeouts and busy servers; the
            # whole search reruns, so nothing is counted twice.
            $p.ResultPageSize = 256
            Invoke-NpiRetry -Activity "$Cmdlet on $srv" -ScriptBlock { @(& $Cmdlet @p) }
        } else { & $Cmdlet @p }
    }.GetNewClosure()
}

# ----------------------------------------------------------------------------- the fakes

function New-NpiFixtureInvoker {
    <#
    .SYNOPSIS
        A fake Microsoft Graph and Resource Manager served from a fixture estate file, for labs and
        tests. GET only unless -AllowWrite, which accepts only the two writes Chapter 02 declares.
        Collections come in pages of -PageSize with a next link on the same host. Every call is
        recorded in .Calls, and writes change .Estate so a test can read the result back.
    .EXAMPLE
        # The fictional estate in pages of two; $fake.Calls lists every request it received.
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json -PageSize 2
        $reader = New-NpiReader -Cloud gcc -Task inventory -Invoke $fake.Invoke
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path, [int]$PageSize = 2, [string]$Cloud = 'gcc', [switch]$AllowWrite)
    $t = Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json -AsHashtable -Depth 50
    $c = Get-NpiCloud -Cloud $Cloud
    $state = [pscustomobject]@{ Estate = $t; Calls = [Collections.Generic.List[object]]::new(); PageSize = $PageSize; Graph = $c.Graph; Arm = $c.Arm; AllowWrite = [bool]$AllowWrite; Invoke = $null }
    $s = $state
    $state.Invoke = { param($Method, $Uri, $Body, $Headers) Invoke-NpiFake -State $s -Method $Method -Uri $Uri -Body $Body -Headers $Headers }.GetNewClosure()
    $state
}

function Get-NpiFakeOwners {
    param($Estate, [string]$Kind, [string]$Id)
    $map = $Estate.graph[$Kind]
    if ($map.ContainsKey($Id)) { @($map[$Id]) } else { @() }
}

function Invoke-NpiFake {
    <#
    .SYNOPSIS
        The fake's request handler, called through the scriptblock New-NpiFixtureInvoker returns. It
        records the call in -State.Calls, serves the Graph and Resource Manager routes the chapters use
        from the fixture estate in pages, and applies the two declared writes only when the state
        allows writes. Returns the response body as a hashtable; throws for a route it doesn't know.
    .EXAMPLE
        # Usually called through $fake.Invoke; called directly here for the first page of applications.
        $fake = New-NpiFixtureInvoker -Path tests/fixtures/estate.json
        Invoke-NpiFake -State $fake -Method GET -Uri 'https://graph.microsoft.com/v1.0/applications'
    #>
    param($State, [string]$Method, [string]$Uri, $Body, $Headers)
    $State.Calls.Add([pscustomobject]@{ Method = $Method; Uri = $Uri; Body = $Body; Headers = $Headers })
    $g = $State.Estate.graph
    $u = [Uri]$Uri
    $path = [Uri]::UnescapeDataString($u.AbsolutePath)
    $q = @{}
    foreach ($pair in $u.Query.TrimStart('?').Split('&', [StringSplitOptions]::RemoveEmptyEntries)) {
        $kv = $pair.Split('=', 2); $q[[Uri]::UnescapeDataString($kv[0])] = if ($kv.Count -gt 1) { [Uri]::UnescapeDataString($kv[1]) } else { '' }
    }
    $base = "$($u.Scheme)://$($u.Host)"
    $page = {
        param([object[]]$All)
        $skip = if ($q.ContainsKey('$skiptoken')) { [int]$q['$skiptoken'] } else { 0 }
        $slice = @($All | Select-Object -Skip $skip -First $State.PageSize)
        $resp = @{ value = $slice }
        if ($skip + $State.PageSize -lt @($All).Count) {
            $rest = ($q.GetEnumerator() | Where-Object Key -NE '$skiptoken' | Sort-Object Key | ForEach-Object { "$($_.Key)=$([Uri]::EscapeDataString($_.Value))" }) -join '&'
            $link = "$base$($u.AbsolutePath)?" + ($(if ($rest) { "$rest&" } else { '' })) + "`$skiptoken=$($skip + $State.PageSize)"
            if ($base -eq $State.Arm) { $resp['nextLink'] = $link } else { $resp['@odata.nextLink'] = $link }
        }
        if ($q.ContainsKey('$count') -and $q['$count'] -eq 'true') { $resp['@odata.count'] = @($All).Count }
        $resp
    }

    if ($base -eq $State.Graph) {
        if ($Method -eq 'GET') {
            switch -Regex ($path) {
                '^/v1\.0/applications$' { return & $page @($g.applications) }
                '^/v1\.0/applications/([^/]+)/owners$' { return & $page @(Get-NpiFakeOwners $State.Estate 'applicationOwners' $Matches[1]) }
                '^/v1\.0/applications/([^/]+)/federatedIdentityCredentials$' {
                    $id = $Matches[1]; return & $page @($(if ($g.federatedIdentityCredentials.ContainsKey($id)) { $g.federatedIdentityCredentials[$id] } else { @() }))
                }
                "^/v1\.0/servicePrincipals\(appId='([^']+)'\)$" {
                    $appId = $Matches[1]; $sp = @($g.servicePrincipals | Where-Object { $_.appId -eq $appId })
                    if ($sp.Count -ne 1) { throw "404 servicePrincipal appId $appId" }
                    return $sp[0]
                }
                '^/v1\.0/servicePrincipals$' {
                    $rows = @($g.servicePrincipals)
                    if ($q.ContainsKey('$filter')) {
                        $f = $q['$filter']
                        if ($f -notmatch '^owners/\$count eq \d+( or owners/\$count eq \d+)*$') { throw "The fake supports only owners/`$count filters, not: $f" }
                        # Learn: $count on directory objects is an advanced query, which needs ConsistencyLevel: eventual and $count=true.
                        if (-not $Headers -or $Headers['ConsistencyLevel'] -ne 'eventual' -or $q['$count'] -ne 'true') { throw '400 Bad Request: this query needs the ConsistencyLevel: eventual header and $count=true' }
                        $wanted = @([regex]::Matches($f, 'eq (\d+)') | ForEach-Object { [int]$_.Groups[1].Value })
                        $rows = @($rows | Where-Object { @(Get-NpiFakeOwners $State.Estate 'servicePrincipalOwners' $_.id).Count -in $wanted })
                    }
                    return & $page $rows
                }
                '^/v1\.0/servicePrincipals/([^/]+)/owners$' { return & $page @(Get-NpiFakeOwners $State.Estate 'servicePrincipalOwners' $Matches[1]) }
                '^/v1\.0/servicePrincipals/([^/]+)/appRoleAssignedTo$' {
                    $id = $Matches[1]; return & $page @($g.appRoleAssignedTo | Where-Object { $_.resourceId -eq $id })
                }
                '^/v1\.0/oauth2PermissionGrants$' { return & $page @($g.oauth2PermissionGrants) }
                '^/v1\.0/users/([^/]+)$' {
                    $key = $Matches[1]
                    $user = @($g.users | Where-Object { $_.id -eq $key -or $_.userPrincipalName -eq $key })
                    if ($user.Count -ne 1) { throw "404 user $key" }
                    return $user[0]
                }
            }
            throw "The fake has no Graph route for GET $path"
        }
        if (-not $State.AllowWrite) { throw "The fake refuses $Method" }
        switch -Regex ($path) {
            '^/v1\.0/servicePrincipals/([^/]+)$' {
                if ($Method -ne 'PATCH') { break }
                $id = $Matches[1]; $sp = @($g.servicePrincipals | Where-Object { $_.id -eq $id })
                if ($sp.Count -ne 1) { throw "404 servicePrincipal $id" }
                foreach ($k in $Body.Keys) { $sp[0][$k] = $Body[$k] }
                return @{}
            }
            '^/v1\.0/applications/([^/]+)/owners/\$ref$' {
                if ($Method -ne 'POST') { break }
                $id = $Matches[1]
                if ($Body['@odata.id'] -notmatch '/directoryObjects/([0-9a-f-]{36})$') { throw '400 Bad Request: @odata.id must reference a directory object' }
                $oid = $Matches[1]
                $u2 = @($g.users | Where-Object { $_.id -eq $oid }); $sp2 = @($g.servicePrincipals | Where-Object { $_.id -eq $oid })
                $type = if ($u2.Count) { '#microsoft.graph.user' } elseif ($sp2.Count) { '#microsoft.graph.servicePrincipal' } else { throw "404 directoryObject $oid" }
                if (-not $g.applicationOwners.ContainsKey($id)) { $g.applicationOwners[$id] = @() }
                if (@($g.applicationOwners[$id] | Where-Object { $_.id -eq $oid }).Count) { throw '400 Bad Request: one or more added object references already exist' }
                $g.applicationOwners[$id] = @($g.applicationOwners[$id]) + @(@{ '@odata.type' = $type; id = $oid })
                return @{}
            }
        }
        throw "The fake has no Graph route for $Method $path"
    }
    if ($base -eq $State.Arm) {
        if ($Method -ne 'GET') { throw "The fake refuses $Method to Resource Manager" }
        if ($path -match '^(/subscriptions/.+/providers/Microsoft\.ManagedIdentity/userAssignedIdentities/[^/]+)/federatedIdentityCredentials$') {
            if ($q['api-version'] -ne '2024-11-30') { throw "Unexpected api-version $($q['api-version'])" }
            $rid = $Matches[1]
            $key = @($State.Estate.azure.Keys | Where-Object { $_ -ieq $rid })
            if (-not $key) { throw "404 $rid" }
            return & $page @($State.Estate.azure[$key[0]].federatedIdentityCredentials)
        }
        throw "The fake has no Resource Manager route for $path"
    }
    throw "The fake refuses host $base"
}

# Bits of userAccountControl the fake turns into the properties Get-ADUser computes.
$script:Uac = @{ Disabled = 0x2; DontExpirePassword = 0x10000; TrustedForDelegation = 0x80000; TrustedToAuthForDelegation = 0x1000000 }
$script:AdAttributeMap = @{
    serviceprincipalname = 'ServicePrincipalName'; samaccountname = 'SamAccountName'; description = 'Description'
    'msds-allowedtodelegateto' = 'AllowedToDelegateTo'; useraccountcontrol = 'UserAccountControl'
    objectcategory = 'ObjectCategory'; objectclass = 'ObjectClass'
}

function Test-NpiLdapFilter {
    <#
    .SYNOPSIS
    The fake's LDAP evaluator: (&...), (|...), (attr=*), (attr=value) with * wildcards, and the
    bitwise-AND matching rule 1.2.840.113556.1.4.803. Anything else throws, so a query the fake
    can't evaluate fails a test instead of returning a wrong answer.
    Returns $true when -Object (a fixture AD object) matches -Filter, else $false.
    .EXAMPLE
        # True: the object is a person with a service principal name.
        Test-NpiLdapFilter -Filter '(&(objectCategory=person)(servicePrincipalName=*))' -Object @{ ObjectCategory = 'person'; ServicePrincipalName = @('HTTP/web01') }
    #>
    param([Parameter(Mandatory)][string]$Filter, [Parameter(Mandatory)]$Object)
    $f = $Filter.Trim()
    if (-not ($f.StartsWith('(') -and $f.EndsWith(')'))) { throw "Unexpected LDAP filter: $f" }
    $inner = $f.Substring(1, $f.Length - 2)
    if ($inner[0] -in '&', '|') {
        $parts = [Collections.Generic.List[string]]::new(); $depth = 0; $start = -1
        for ($i = 1; $i -lt $inner.Length; $i++) {
            if ($inner[$i] -eq '(') { if ($depth -eq 0) { $start = $i }; $depth++ }
            elseif ($inner[$i] -eq ')') { $depth--; if ($depth -eq 0) { $parts.Add($inner.Substring($start, $i - $start + 1)) } }
        }
        $results = @($parts | ForEach-Object { Test-NpiLdapFilter -Filter $_ -Object $Object })
        if ($inner[0] -eq '&') { return -not ($results -contains $false) } else { return $results -contains $true }
    }
    if ($inner -match '^([A-Za-z-]+):1\.2\.840\.113556\.1\.4\.803:=(\d+)$') {
        $bit = [int64]$Matches[2]
        return (([int64]$Object.UserAccountControl) -band $bit) -eq $bit
    }
    if ($inner -notmatch '^([A-Za-z-]+)=(.*)$') { throw "Unexpected LDAP term: $inner" }
    $attr = $Matches[1]; $val = $Matches[2]
    $prop = $script:AdAttributeMap[$attr.ToLowerInvariant()]
    if (-not $prop) { throw "The fake doesn't know the attribute $attr" }
    $values = @($(if ($Object.ContainsKey($prop)) { $Object[$prop] } else { $null }) | Where-Object { $null -ne $_ -and "$_" -ne '' })
    if ($val -eq '*') { return $values.Count -gt 0 }
    $like = $val
    foreach ($v in $values) { if ("$v" -like $like) { return $true } }
    $false
}

function ConvertTo-NpiFakeAdObject {
    # Shape a fixture object the way the AD cmdlets return it, with the computed properties.
    param([hashtable]$Source)
    $O = @{ PasswordLastSet = $null; LastLogonDate = $null; ServicePrincipalName = @(); MemberOf = @(); Description = $null; UserPrincipalName = $null; AllowedToDelegateTo = @() }
    foreach ($k in $Source.Keys) { $O[$k] = $Source[$k] }
    $uac = [int64]$O.UserAccountControl
    $out = [ordered]@{
        SamAccountName             = $O.SamAccountName
        ObjectGUID                 = [guid]$O.ObjectGUID
        ObjectClass                = $O.ObjectClass
        DistinguishedName          = $O.DistinguishedName
        Enabled                    = -not ($uac -band $script:Uac.Disabled)
        PasswordNeverExpires       = [bool]($uac -band $script:Uac.DontExpirePassword)
        TrustedForDelegation       = [bool]($uac -band $script:Uac.TrustedForDelegation)
        TrustedToAuthForDelegation = [bool]($uac -band $script:Uac.TrustedToAuthForDelegation)
        userAccountControl         = $uac
        PasswordLastSet            = if ($O.PasswordLastSet) { [datetime]::Parse($O.PasswordLastSet, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal) } else { $null }
        LastLogonDate              = if ($O.LastLogonDate) { [datetime]::Parse($O.LastLogonDate, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal) } else { $null }
        ServicePrincipalName       = @($O.ServicePrincipalName)
        MemberOf                   = @($O.MemberOf)
        Description                = $O.Description
        UserPrincipalName          = $O.UserPrincipalName
        'msDS-AllowedToDelegateTo' = @($O.AllowedToDelegateTo)
    }
    if ($O.ContainsKey('PrincipalsAllowedToRetrieveManagedPassword')) { $out.PrincipalsAllowedToRetrieveManagedPassword = @($O.PrincipalsAllowedToRetrieveManagedPassword) }
    if ($O.ContainsKey('HostComputers')) { $out.HostComputers = @($O.HostComputers) }
    [pscustomobject]$out
}

function New-NpiFixtureAdInvoker {
    <#
    .SYNOPSIS
        A fake Active Directory served from the fixture's "ad" section: Get-ADUser with -LDAPFilter
        or -Identity, Get-ADServiceAccount with -Filter * or -Identity, and Disable-ADAccount only
        with -AllowWrite. Every call is recorded in .Calls.
    .EXAMPLE
        # The fixture's AD; the scriptblock takes a cmdlet name and its parameters.
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        & $ad.Invoke 'Get-ADUser' @{ Identity = 'svc-hrsync' }
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][string]$Path, [switch]$AllowWrite)
    $t = Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json -AsHashtable -Depth 50
    $state = [pscustomobject]@{ Estate = $t; Calls = [Collections.Generic.List[object]]::new(); AllowWrite = [bool]$AllowWrite; Invoke = $null }
    $s = $state
    $state.Invoke = { param($Cmdlet, [hashtable]$Params) Invoke-NpiFakeAd -State $s -Cmdlet $Cmdlet -Params $Params }.GetNewClosure()
    $state
}

function Invoke-NpiFakeAd {
    <#
    .SYNOPSIS
        The fake Active Directory's handler, called through the scriptblock New-NpiFixtureAdInvoker
        returns. It records the call, answers Get-ADUser and Get-ADServiceAccount from the fixture's
        "ad" section with the properties the real cmdlets compute, and runs Disable-ADAccount only when
        the state allows writes. Throws for any other cmdlet or parameter set.
    .EXAMPLE
        # Usually called through $ad.Invoke; called directly here for one account.
        $ad = New-NpiFixtureAdInvoker -Path tests/fixtures/estate.json
        Invoke-NpiFakeAd -State $ad -Cmdlet Get-ADUser -Params @{ Identity = 'svc-hrsync' }
    #>
    param($State, [string]$Cmdlet, [hashtable]$Params)
    $State.Calls.Add([pscustomobject]@{ Cmdlet = $Cmdlet; Params = $Params })
    $ad = $State.Estate.ad
    $find = {
        param([object[]]$Pool, [string]$Identity)
        $hit = @($Pool | Where-Object { $_.SamAccountName -eq $Identity -or $_.ObjectGUID -eq $Identity -or $_.DistinguishedName -eq $Identity })
        if ($hit.Count -ne 1) { throw "Cannot find an object with identity: '$Identity'" }
        $hit[0]
    }
    switch ($Cmdlet) {
        'Get-ADUser' {
            $pool = @($ad.objects | Where-Object { $_.ObjectClass -eq 'user' })
            if ($Params.ContainsKey('Identity')) { return ConvertTo-NpiFakeAdObject (& $find $pool $Params.Identity) }
            if (-not $Params.ContainsKey('LDAPFilter')) { throw 'The fake Get-ADUser supports -LDAPFilter or -Identity only' }
            return @($pool | Where-Object { Test-NpiLdapFilter -Filter $Params.LDAPFilter -Object $_ } | ForEach-Object { ConvertTo-NpiFakeAdObject $_ })
        }
        'Get-ADServiceAccount' {
            $pool = @($ad.serviceAccounts)
            if ($Params.ContainsKey('Identity')) { return ConvertTo-NpiFakeAdObject (& $find $pool $Params.Identity) }
            if ($Params.Filter -ne '*') { throw 'The fake Get-ADServiceAccount supports -Filter * or -Identity only' }
            return @($pool | ForEach-Object { ConvertTo-NpiFakeAdObject $_ })
        }
        'Disable-ADAccount' {
            if (-not $State.AllowWrite) { throw 'The fake refuses Disable-ADAccount' }
            $o = & $find (@($ad.objects) + @($ad.serviceAccounts)) $Params.Identity
            $o.UserAccountControl = [int64]$o.UserAccountControl -bor $script:Uac.Disabled
            return
        }
    }
    throw "The fake refuses $Cmdlet"
}

# ----------------------------------------------------------------------------- Tier 0 objects (WD-187)

# The pipeline's own gMSA, the assessment gMSA, the help desk request pipeline's gMSA and their retriever
# groups. They live in the Tier 0 OU, where the pipeline has no permission entry, and a Tier 0
# administrator changes them by hand (WD-187, WD-188).
$script:Tier0Accounts = @('gmsa-msapipe', 'gmsa-fmpassess', 'gmsa-fmphelpdesk')
$script:Tier0Groups = @('DL-gMSA-msapipe-Hosts', 'DL-gMSA-fmpassess-Hosts', 'DL-gMSA-fmphelpdesk-Hosts')

function Get-NpiTier0Ou {
    <#
    .SYNOPSIS
        Reads tier0ServiceAccountOu from a standard file's settings (WD-187) and checks it: an OU's
        distinguished name, and not the same as, inside or above any OU named in -Others (the
        service-account, holding and retriever-group OUs the pipeline can write). Returns '' when
        the settings don't name one.
    .EXAMPLE
        # The Tier 0 OU from a Chapter 06 ad-standard.json, checked against its other OUs.
        $std = Get-Content tests/fixtures/ch06/inputs/ad-standard.json -Raw | ConvertFrom-Json -AsHashtable
        Get-NpiTier0Ou -Settings $std -Others @($std.serviceAccountOu, $std.holdingOu) -Source 'ad-standard.json'
    #>
    param($Settings, [string[]]$Others = @(), [string]$Source = 'the standard')
    $v = if ($Settings -is [Collections.IDictionary]) { "$($Settings['tier0ServiceAccountOu'])" } elseif ($Settings -and $Settings.PSObject.Properties['tier0ServiceAccountOu']) { "$($Settings.tier0ServiceAccountOu)" } else { '' }
    if (-not $v) { return '' }
    if ($v -notmatch '^OU=.+,DC=') { throw "${Source}: tier0ServiceAccountOu must be an OU's distinguished name, not '$v'." }
    foreach ($o in @($Others | Where-Object { $_ })) {
        if ($o -ieq $v -or $o.EndsWith(",$v", [StringComparison]::OrdinalIgnoreCase) -or $v.EndsWith(",$o", [StringComparison]::OrdinalIgnoreCase)) {
            throw "${Source}: tier0ServiceAccountOu must be its own OU, not $o or inside or above it: the pipeline has no permission there (WD-187)."
        }
    }
    $v
}

function Test-NpiTier0Object {
    <#
    .SYNOPSIS
        Says why a name or distinguished name is a Tier 0 object that no plan, check or write of
        this kit may change (WD-187, WD-188): the pipeline's gMSA gmsa-msapipe$, the assessment
        gMSA gmsa-fmpassess$, the help desk request pipeline's gMSA gmsa-fmphelpdesk$, their
        DL-gMSA-<name>-Hosts groups, or anything in -Tier0Ou. Returns '' when it isn't one.
    .EXAMPLE
        # Both return a reason; a Tier 0 administrator changes these objects by hand.
        Test-NpiTier0Object -Value 'gmsa-msapipe$'
        Test-NpiTier0Object -Value 'CN=DL-gMSA-payroll-Hosts,OU=Tier 0 Service Accounts,DC=corp,DC=contoso,DC=example' -Tier0Ou 'OU=Tier 0 Service Accounts,DC=corp,DC=contoso,DC=example'
    #>
    param([string]$Value, [string]$Tier0Ou = '')
    $v = "$Value".Trim()
    if (-not $v) { return '' }
    $cn = if ($v -match '^CN=([^,]+),') { $Matches[1] } else { $v }
    $bare = $cn.TrimEnd('$')
    if ($bare -in $script:Tier0Accounts -or $bare -in $script:Tier0Groups) { return "$cn is a Tier 0 object: a Tier 0 administrator changes it by hand, and the pipeline never writes it (WD-187, WD-188)" }
    if ($Tier0Ou -and ($v -ieq $Tier0Ou -or $v.EndsWith(",$Tier0Ou", [StringComparison]::OrdinalIgnoreCase))) { return "$v is in the Tier 0 OU ($Tier0Ou), where the pipeline has no permission (WD-187)" }
    ''
}

# ----------------------------------------------------------------------------- findings and the run

function New-NpiFinding {
    <#
    .SYNOPSIS
        A finding with a stable ID, Rule:ObjectKey, so the same gap keeps its ID from run to run.
        Returns an object with Id, Rule, Severity, ObjectKey, Object and Issue.
    .EXAMPLE
        # Id is NPI-INV-04:app:0a000000-0000-4000-8000-000000000002.
        New-NpiFinding -Rule 'NPI-INV-04' -Severity Warn -ObjectKey 'app:0a000000-0000-4000-8000-000000000002' -Object 'HR Connector (AppRegistration)' -Issue 'Holds 1 client secret(s)'
    #>
    param([string]$Rule, [ValidateSet('Finding', 'Warn', 'Info')][string]$Severity, [string]$ObjectKey, [string]$Object, [string]$Issue)
    [pscustomobject]@{ Id = "$Rule`:$ObjectKey"; Rule = $Rule; Severity = $Severity; ObjectKey = $ObjectKey; Object = $Object; Issue = $Issue }
}

function Write-NpiJson {
    <#
    .SYNOPSIS
        Writes -Value to -Path as JSON (depth 20), UTF-8 without a byte order mark and with LF line
        endings on every platform, so a manifest's hashes are the same on Windows and Linux. Returns
        nothing.
    .EXAMPLE
        # A full path: the .NET write doesn't follow the PowerShell location.
        Write-NpiJson -Path (Join-Path ([IO.Path]::GetTempPath()) 'sample.json') -Value @{ task = 'inventory'; asOf = '2026-10-30' }
    #>
    param([string]$Path, $Value)
    # LF on every platform: ConvertTo-Json uses the platform newline, and the manifest hashes these files.
    [IO.File]::WriteAllText($Path, (ConvertTo-Json -InputObject $Value -Depth 20).Replace("`r`n", "`n") + "`n", [Text.UTF8Encoding]::new($false))
}

function Get-NpiFileHash {
    <#
    .SYNOPSIS
        Returns the lowercase hexadecimal SHA-256 of one file, the form every manifest records.
    .EXAMPLE
        # The hash a run records for the call list it read.
        Get-NpiFileHash -Path config/calls.json
    #>
    param([Parameter(Mandatory)][string]$Path)
    (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Export-NpiRun {
    <#
    .SYNOPSIS
        Write a run's outputs and a manifest: the task, mode, cloud, tenant ID, domain, as-of date,
        the permissions and rights the task holds, every request or AD read, and the SHA-256 of each
        file, so the ISSO can check what the evidence is and how it was read.
    .EXAMPLE
        # $reader read the estate; $rows and $findings are the inventory's output.
        Export-NpiRun -OutputPath out/inventory -Task inventory -Cloud gcc -TenantId c0ffee00-0000-4000-8000-000000000001 -Domain corp.contoso.example `
            -AsOf 2026-10-30 -Evidence $reader.Evidence.ToArray() -Files @{ 'register.json' = $rows; 'findings.json' = $findings }
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$OutputPath,
        [Parameter(Mandatory)][string]$Task,
        [Parameter(Mandatory)][hashtable]$Files,
        [Parameter(Mandatory)][string]$Cloud,
        [Parameter(Mandatory)][string]$TenantId,
        [string]$Domain,
        [string]$AsOf,
        [object[]]$Evidence = @(),
        [string]$Mode = 'Fixture',
        [hashtable]$Extra = @{}
    )
    $OutputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
    New-Item -ItemType Directory -Force -Path $OutputPath | Out-Null
    $hashes = [ordered]@{}
    foreach ($name in ($Files.Keys | Sort-Object)) {
        $p = Join-Path $OutputPath $name
        $v = $Files[$name]
        if ($name.EndsWith('.csv')) {
            $csv = (@($v) | ConvertTo-Csv -NoTypeInformation) -join "`n"
            [IO.File]::WriteAllText($p, $csv + "`n", [Text.UTF8Encoding]::new($false))
        } else { Write-NpiJson -Path $p -Value $v }
        $hashes[$name] = Get-NpiFileHash -Path $p
    }
    $perm = Get-NpiRequiredPermission -Task $Task
    $manifest = [ordered]@{
        task = $Task; mode = $Mode; cloud = $Cloud; tenantId = $TenantId; domain = $Domain; asOf = $AsOf
        generated = [DateTime]::UtcNow.ToString('o')
        graphPermissions = $perm.GraphPermissions; azureRoles = $perm.AzureRoles; adRights = $perm.AdRights
        requests = @($Evidence | ForEach-Object { [ordered]@{ call = $_.Call; method = $_.Method; target = $_.Target; at = $_.At } })
        files = $hashes
    }
    foreach ($k in $Extra.Keys) { $manifest[$k] = $Extra[$k] }
    Write-NpiJson -Path (Join-Path $OutputPath 'manifest.json') -Value $manifest
    Get-Item -LiteralPath (Join-Path $OutputPath 'manifest.json')
}


function Write-NpiInputManifest {
    <#
    .SYNOPSIS
        Writes input-manifest.json before a run reads anything: every input file (settings, call
        list, fixture, server-service inventory) and the kit's own modules and scripts, each with
        its size and SHA-256, and the sources it will read (cloud, tenant, domain). Returns the
        file, whose hash Export-NpiRun records in manifest.json.
    .EXAMPLE
        Write-NpiInputManifest -OutputPath out/inventory -Task inventory -Cloud gcc -TenantId c0ffee00-0000-4000-8000-000000000001 -Domain corp.contoso.example -InputPath @{ config = 'config/register.json' }
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][string]$OutputPath,
        [Parameter(Mandatory)][string]$Task,
        [Parameter(Mandatory)][string]$Cloud,
        [string]$TenantId,
        [string]$Domain,
        [string]$Mode = 'Fixture',
        [hashtable]$InputPath = @{}
    )
    $OutputPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
    New-Item -ItemType Directory -Force -Path $OutputPath | Out-Null
    $kitRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
    $kit = @(Get-ChildItem -LiteralPath $kitRoot -Recurse -File -Include *.ps1, *.psm1, *.psd1 |
            Where-Object { $_.FullName -notmatch '[\\/](tests[^\\/]*|deploy)[\\/]' } | Sort-Object FullName | ForEach-Object {
                [ordered]@{ path = [IO.Path]::GetRelativePath($kitRoot, $_.FullName).Replace('\', '/'); sizeBytes = $_.Length; sha256 = Get-NpiFileHash -Path $_.FullName }
            })
    $inputs = @(foreach ($k in ($InputPath.Keys | Sort-Object)) {
            $p = $InputPath[$k]
            if (-not $p) { continue }
            if (Test-Path -LiteralPath $p -PathType Leaf) {
                $i = Get-Item -LiteralPath $p
                [ordered]@{ input = $k; path = $i.FullName; sizeBytes = $i.Length; lastWriteUtc = $i.LastWriteTimeUtc.ToString('o'); sha256 = Get-NpiFileHash -Path $i.FullName }
            } else { [ordered]@{ input = $k; path = "$p"; sizeBytes = $null; lastWriteUtc = $null; sha256 = $null } }
        })
    $m = [ordered]@{
        task = $Task; mode = $Mode; cloud = $Cloud; tenantId = $TenantId; domain = $Domain
        created = [DateTime]::UtcNow.ToString('o'); inputs = $inputs; kit = $kit
    }
    $path = Join-Path $OutputPath 'input-manifest.json'
    Write-NpiJson -Path $path -Value $m
    Get-Item -LiteralPath $path
}

function ConvertTo-NpiDirectoryEvidence {
    <#
    .SYNOPSIS
        One directory evidence record for one AD identity: the attributes as the declared read
        returned them, the read that returned them (call ID, cmdlet and parameters, time), and a
        SHA-256 of the attributes (over attributesJson, the exact text hashed), so the record can
        be checked against the directory later.
    .EXAMPLE
        $read = [pscustomobject]@{ Call = 'ad-service-users'; Target = 'Get-ADUser -LDAPFilter (...)'; At = '2026-10-30T12:00:00Z' }
        ConvertTo-NpiDirectoryEvidence -Object ([pscustomobject]@{ SamAccountName = 'svc-x'; ObjectGUID = 'ad000000-0000-4000-8000-000000000099'; Enabled = $true }) -Properties SamAccountName, Enabled -Read $read
    #>
    param([Parameter(Mandatory)]$Object, [Parameter(Mandatory)][string[]]$Properties, $Read)
    $attrs = [ordered]@{}
    foreach ($n in (@('SamAccountName', 'DistinguishedName', 'ObjectClass') + $Properties | Select-Object -Unique)) {
        $p = $Object.PSObject.Properties[$n]
        if (-not $p -or $null -eq $p.Value) { continue }
        $v = $p.Value
        if ($v -is [datetime]) { $v = $v.ToUniversalTime().ToString('o') }
        elseif ($v -is [Collections.IEnumerable] -and $v -isnot [string]) { $v = @($v | ForEach-Object { "$_" } | Sort-Object) }
        elseif ($v -is [guid]) { $v = "$v" }
        $attrs[$n] = $v
    }
    $canonical = ConvertTo-Json -InputObject $attrs -Depth 5 -Compress
    $bytes = [Text.Encoding]::UTF8.GetBytes($canonical)
    $hash = -join ([Security.Cryptography.SHA256]::HashData($bytes) | ForEach-Object { $_.ToString('x2') })
    [ordered]@{
        identityId = "ad:$($Object.ObjectGUID)"; samAccountName = "$($Object.SamAccountName)"; objectClass = "$(@($Object.ObjectClass)[-1])"
        readBy = if ($Read) { $Read.Call } else { $null }; read = if ($Read) { $Read.Target } else { $null }; readAt = if ($Read) { $Read.At } else { $null }
        attributes = $attrs
        # The exact text hashed: check a record with SHA-256 over attributesJson as UTF-8.
        attributesJson = $canonical; attributesSha256 = $hash
    }
}

Export-ModuleMember -Function Write-NpiInputManifest, ConvertTo-NpiDirectoryEvidence, Get-NpiCloud, Get-NpiCallList, Get-NpiCall, Get-NpiTask, Get-NpiRequiredPermission, New-NpiReader, Resolve-NpiUri,
    Assert-NpiHost, Invoke-NpiList, Invoke-NpiGetOne, Invoke-NpiAdRead, New-NpiLiveInvoker, New-NpiLiveAdInvoker, New-NpiFixtureInvoker,
    Invoke-NpiFake, Test-NpiLdapFilter, Test-NpiTransientError, Invoke-NpiRetry, Set-NpiProgressPreference, Write-NpiProgress, New-NpiFixtureAdInvoker, Invoke-NpiFakeAd, Get-NpiTier0Ou, Test-NpiTier0Object, New-NpiFinding, Write-NpiJson, Get-NpiFileHash, Export-NpiRun
