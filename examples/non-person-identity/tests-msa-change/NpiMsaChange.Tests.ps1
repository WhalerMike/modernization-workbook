#Requires -Version 7.1
# A change to an existing managed service account: Chapter 12's check of a RequestKind Change, and Chapter 06's
# change plan (New-NpiKrbChangePlan) through the same hashed write path. Kept outside tests/ so the count that
# Chapters 01 to 10's Lab 1 prints (Invoke-Pester -Path tests) doesn't change; tests/test_msa_change.py runs it.
BeforeAll {
    $script:Kit = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
    Import-Module (Join-Path $script:Kit 'powershell/NpiKerberosIsland/NpiKerberosIsland.psm1') -Force
    Import-Module (Join-Path $script:Kit 'powershell/NpiGmsaStandard/NpiGmsaStandard.psm1') -Force
    $script:F = Join-Path $script:Kit 'tests/fixtures/ch06/change'
    $script:Std = Join-Path $script:Kit 'tests/fixtures/ch06/inputs/ad-standard.json'
    $script:Dates = Join-Path $script:Kit 'tests/fixtures/ch03/inputs/program-dates.json'
    $script:Tenant = 'c0ffee00-0000-4000-8000-000000000001'
    $script:AsOf = [datetime]::Parse('2026-11-28T12:00:00Z', [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AdjustToUniversal)
    $script:Tmp = Join-Path ([IO.Path]::GetTempPath()) ("npi-chg-{0}" -f [guid]::NewGuid())
    New-Item -ItemType Directory -Force $script:Tmp | Out-Null
    function Get-Req([string]$Id) { Join-Path $script:F "requests/$Id.json" }
    function New-Fake([switch]$Write) { New-NpiKrbFixtureAdInvoker -EstatePath (Join-Path $script:F 'estate.json') -KerberosPath (Join-Path $script:F 'ad-kerberos.json') -AllowWrite:$Write }
    function New-Plan([string]$RequestPath, $Fake = (New-Fake)) {
        New-NpiKrbChangePlan -RequestPath $RequestPath -AdStandardPath $script:Std -Reader (New-NpiKrbReader -AdInvoke $Fake.Invoke) -TenantId $script:Tenant -Domain corp.contoso.example -Cloud gcc -AsOf $script:AsOf -ProgramDatesPath $script:Dates
    }
    function Save-Plan($Plan) { $p = Join-Path $script:Tmp ("plan-{0}.json" -f [guid]::NewGuid()); Write-NpiJson -Path $p -Value $Plan; [pscustomobject]@{ Path = $p; Sha = (Get-NpiFileHash -Path $p) } }
    function Edit-Req([string]$Id, [scriptblock]$Change) {
        $q = Get-Content (Get-Req $Id) -Raw | ConvertFrom-Json -AsHashtable; & $Change $q
        $p = Join-Path $script:Tmp ("$Id-{0}.json" -f [guid]::NewGuid()); [IO.File]::WriteAllText($p, ($q | ConvertTo-Json -Depth 5)); $p
    }
    function Invoke-Apply($Plan, [string]$RunAs, $Fake) {
        $s = Save-Plan $Plan
        $w = New-NpiKrbWriter -TenantId $script:Tenant -Domain corp.contoso.example -AdInvoke $Fake.Invoke
        Invoke-NpiKrbPlan -PlanPath $s.Path -ApprovedSha256 $s.Sha -Writer $w -AsOf $script:AsOf.AddHours(1) -RunAs $RunAs -Apply
    }
}
AfterAll { Remove-Item -Recurse -Force $script:Tmp -ErrorAction SilentlyContinue }

Describe 'The calls a change uses (config/calls-ch06.json)' {
    It 'declares each change write for kerberos-apply: a gMSA''s run by the pipeline (WD-185), a dMSA''s by a person (WD-163), with its controls and KSIs' {
        $want = [ordered]@{ 'krb-set-retriever-hosts' = 'pipeline'; 'krb-add-spn' = 'pipeline'; 'krb-remove-spn' = 'pipeline'; 'krb-set-tags' = 'pipeline'
            'krb-set-dmsa-retrievers' = 'person'; 'krb-add-dmsa-spn' = 'person'; 'krb-remove-dmsa-spn' = 'person'; 'krb-set-dmsa-tags' = 'person' }
        foreach ($id in $want.Keys) {
            $c = (Get-NpiKrbCall -Id $id)[0]
            $c.method | Should -Be 'WRITE' -Because $id
            $c.runBy | Should -Be $want[$id] -Because $id
            @($c.tasks) | Should -Be @('kerberos-apply') -Because $id
            @($c.controls).Count | Should -BeGreaterThan 0 -Because $id
            @($c.ksis).Count | Should -BeGreaterThan 0 -Because $id
        }
        "$((Get-NpiKrbCall -Id krb-add-spn)[0].cmdlet) $(@((Get-NpiKrbCall -Id krb-add-spn)[0].allowedParams) -join ',')" | Should -Be 'setspn S,Account'
        "$((Get-NpiKrbCall -Id krb-remove-spn)[0].cmdlet) $(@((Get-NpiKrbCall -Id krb-remove-spn)[0].allowedParams) -join ',')" | Should -Be 'setspn D,Account'
        "$((Get-NpiKrbCall -Id krb-add-dmsa-spn)[0].cmdlet) $(@((Get-NpiKrbCall -Id krb-add-dmsa-spn)[0].allowedParams) -join ',')" | Should -Be 'setspn S,Account'
        "$((Get-NpiKrbCall -Id krb-remove-dmsa-spn)[0].cmdlet) $(@((Get-NpiKrbCall -Id krb-remove-dmsa-spn)[0].allowedParams) -join ',')" | Should -Be 'setspn D,Account'
        (Get-NpiKrbCall -Id krb-retriever-group)[0].cmdlet | Should -Be 'Get-ADGroup'
    }
    It 'still never declares a Remove- cmdlet or Add-ADGroupMember' {
        $all = @((Get-NpiKrbCall -Task kerberos-apply).cmdlet | Sort-Object -Unique)
        @($all | Where-Object { $_ -match '^(Remove|Uninstall|Undo|Reset|Clear)-' }) | Should -HaveCount 0
        $all | Should -Not -Contain 'Add-ADGroupMember'
    }
    It 'each task declares exactly the union of its calls'' rights' {
        foreach ($t in 'kerberos-island', 'kerberos-apply') {
            @((Get-NpiKrbTask -Task $t).adRights | Sort-Object) | Should -Be @((Get-NpiKrbRequiredRight -Task $t).AdRights) -Because $t
        }
    }
}

Describe 'Chapter 12 checks a change request (NPI-STD-09) and hands it on as the request itself' {
    BeforeAll {
        $script:Ch12Std = Import-NpiStdStandard -Path (Join-Path $script:Kit 'tests/fixtures/ch12/standard.json')
        function Get-Wrapped([string]$Path) { [pscustomobject]@{ File = "requests/$(Split-Path -Leaf $Path)"; Request = (Get-Content $Path -Raw | ConvertFrom-Json -AsHashtable) } }
    }
    It 'every fixture change passes, gets no Chapter 06 row and is listed under Changes; changes to one account aren''t a name clash' {
        $reqs = @(Get-ChildItem (Join-Path $script:F 'requests') -Filter *.json | Sort-Object Name | ForEach-Object { Get-Wrapped $_.FullName })
        $r = Test-NpiStdRequest -Requests $reqs -Standard $script:Ch12Std -AsOf 2026-11-27
        @($r.Findings | Where-Object Severity -EQ 'Finding') | Should -HaveCount 0
        @($r.Replatform) | Should -HaveCount 0
        @($r.Retrievers.Keys) | Should -HaveCount 0
        @($r.Changes.ChangeType) | Should -Be @('AddHost', 'RemoveHost', 'AddSpn', 'RemoveSpn', 'Tier', 'EndDate', 'AddHost')
    }
    It 'refuses an unknown change type, a host change with no items, and an end date on an account that isn''t kept on Kerberos' {
        $a = Edit-Req 'REQ-2026-0406' { param($q) $q.changeType = 'Owner' }
        $b = Edit-Req 'REQ-2026-0407' { param($q) $q.changeItems = @() }
        $c = Edit-Req 'REQ-2026-0411' { param($q) $q.entraTarget = 'ManagedIdentity' }
        $r = Test-NpiStdRequest -Requests @((Get-Wrapped $a), (Get-Wrapped $b), (Get-Wrapped $c)) -Standard $script:Ch12Std -AsOf 2026-11-27
        @($r.Findings | Where-Object Rule -EQ 'NPI-STD-09') | Should -HaveCount 3
        @($r.Changes) | Should -HaveCount 0
    }
}

Describe 'New-NpiKrbChangePlan: one plan per approved change' {
    It 'AddHost on a gMSA: Set-ADGroup -Replace on its one retriever group with every host after the change, then the host install' {
        $p = New-Plan (Get-Req 'REQ-2026-0406')
        $w = @($p.actions | Where-Object Write)
        $w | Should -HaveCount 1
        $w[0].Action | Should -Be 'SetRetrieverHosts'
        $w[0].Cmdlet | Should -Be 'Set-ADGroup'
        $w[0].RunBy | Should -Be 'pipeline'
        $w[0].Params.Identity | Should -Be 'CN=DL-gMSA-payroll-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example'
        @($w[0].Params.Replace.member) | Should -Be @('CN=PAY01,OU=Servers,DC=corp,DC=contoso,DC=example', 'CN=PAY02,OU=Servers,DC=corp,DC=contoso,DC=example', 'CN=PAY03,OU=Servers,DC=corp,DC=contoso,DC=example')
        @($w[0].Before) | Should -HaveCount 2
        "$($w[0].RequestId) $($w[0].ChangeRecord)" | Should -Be 'REQ-2026-0406 CHG0041206'
        @($p.actions | Where-Object Action -EQ 'AwaitHostInstall').Reason | Should -Match 'Install-ADServiceAccount gmsa-payroll\$'
        $p.change.changeType | Should -Be 'AddHost'
    }
    It 'RemoveHost: the group without the host, then a person uninstalls it; never the last host' {
        $p = New-Plan (Get-Req 'REQ-2026-0407')
        @(@($p.actions | Where-Object Write)[0].Params.Replace.member) | Should -Be @('CN=PAY01,OU=Servers,DC=corp,DC=contoso,DC=example')
        @($p.actions | Where-Object Action -EQ 'AwaitHostUninstall').Reason | Should -Match 'Uninstall-ADServiceAccount gmsa-payroll\$ on PAY02'
        $last = Edit-Req 'REQ-2026-0407' { param($q) $q.hosts = @(); $q.changeItems = @('PAY01', 'PAY02') }
        { New-Plan $last } | Should -Throw '*no host: retire the account*'
    }
    It 'AddHost on a dMSA: its retrievers are its hosts, set by a person' {
        $w = @((New-Plan (Get-Req 'REQ-2026-0412')).actions | Where-Object Write)
        $w[0].Action | Should -Be 'SetDmsaRetrievers'
        $w[0].Cmdlet | Should -Be 'Set-ADServiceAccount'
        $w[0].RunBy | Should -Be 'person'
        @($w[0].Params.PrincipalsAllowedToRetrieveManagedPassword) | Should -HaveCount 2
    }
    It 'AddSpn and RemoveSpn: setspn -S and setspn -D, one action per SPN' {
        $a = @((New-Plan (Get-Req 'REQ-2026-0408')).actions | Where-Object Write)[0]
        "$($a.Cmdlet) -S $($a.Params.S) $($a.Params.Account)" | Should -Be 'setspn -S HTTP/payroll-api.corp.contoso.example gmsa-payroll$'
        $d = @((New-Plan (Get-Req 'REQ-2026-0409')).actions | Where-Object Write)[0]
        "$($d.Cmdlet) -D $($d.Params.D) $($d.Params.Account)" | Should -Be 'setspn -D HTTP/payroll-old.corp.contoso.example gmsa-payroll$'
        "$($a.Call) $($a.RunBy) $($d.Call) $($d.RunBy)" | Should -Be 'krb-add-spn pipeline krb-remove-spn pipeline'
    }
    It 'Tier: the tags rewritten with the new tier, naming this request and change (WD-175)' {
        $w = @((New-Plan (Get-Req 'REQ-2026-0410')).actions | Where-Object Write)[0]
        $w.Action | Should -Be 'RewriteTags'
        "$($w.Call) $($w.RunBy)" | Should -Be 'krb-set-tags pipeline'
        $w.Params.Description | Should -Be 'SystemId=SYS-0412; Owner1=payroll.owner@contoso.example; Owner2=payroll.backup@contoso.example; Sponsor=finance.sponsor@contoso.example; Environment=prod; Tier=R1; EntraTarget=AppRegistrationFederated; Request=REQ-2026-0410; Change=CHG0041210'
        $w.Before | Should -Match 'Tier=R2; .*Request=REQ-2026-0402'
    }
    It 'EndDate: the tags name the change, Chapter 03 records the date, and the date is bounded by the island''s end of life' {
        $p = New-Plan (Get-Req 'REQ-2026-0411')
        @($p.actions.Action) | Should -Be @('RecordEndDate', 'RewriteTags')
        @($p.actions | Where-Object Write)[0].Params.Description | Should -Match 'Tier=R1; EntraTarget=KeepKerberos; Request=REQ-2026-0411; Change=CHG0041211$'
        $p.inputs.Keys | Should -Contain 'program-dates.json'
        $late = Edit-Req 'REQ-2026-0411' { param($q) $q.endDate = '2028-12-31' }
        { New-Plan $late } | Should -Throw "*after the island's end of life (2028-06-30)*"
    }
    It 'the same request and AD give the same plan, byte for byte' {
        (Save-Plan (New-Plan (Get-Req 'REQ-2026-0406'))).Sha | Should -Be (Save-Plan (New-Plan (Get-Req 'REQ-2026-0406'))).Sha
    }
}

Describe 'What New-NpiKrbChangePlan refuses' {
    It 'a request that isn''t approved, has no change record, or isn''t a change' {
        { New-Plan (Edit-Req 'REQ-2026-0406' { param($q) $q.status = 'PENDING' }) } | Should -Throw '*APPROVED*'
        { New-Plan (Edit-Req 'REQ-2026-0406' { param($q) $q.changeRecord = '' }) } | Should -Throw '*change record*'
        { New-Plan (Edit-Req 'REQ-2026-0406' { param($q) $q.requestKind = 'New' }) } | Should -Throw "*isn't Change*"
    }
    It 'an owner change dressed as a tier change, and a tier that doesn''t change' {
        { New-Plan (Edit-Req 'REQ-2026-0410' { param($q) $q.owners = @('someone.else@contoso.example', 'payroll.backup@contoso.example') }) } | Should -Throw '*form 03*'
        { New-Plan (Edit-Req 'REQ-2026-0410' { param($q) $q.riskTier = 'R2' }) } | Should -Throw '*already R2*'
    }
    It 'a request whose list after the change doesn''t match AD with the change applied' {
        { New-Plan (Edit-Req 'REQ-2026-0406' { param($q) $q.hosts = @('PAY01', 'PAY03') }) } | Should -Throw "*aren't AD's retrievers*"
        { New-Plan (Edit-Req 'REQ-2026-0408' { param($q) $q.spns = @('HTTP/payroll-api.corp.contoso.example') }) } | Should -Throw "*aren't AD's SPNs*"
    }
    It 'an SPN already on the account, or not in Learn''s form, and an account that doesn''t exist' {
        { New-Plan (Edit-Req 'REQ-2026-0408' { param($q) $q.changeItems = @('HTTP/payroll.corp.contoso.example') }) } | Should -Throw '*already on gmsa-payroll$*'
        { New-Plan (Edit-Req 'REQ-2026-0408' { param($q) $q.changeItems = @('payroll-api'); $q.spns += 'payroll-api' }) } | Should -Throw "*Learn's*form*"
        { New-Plan (Edit-Req 'REQ-2026-0406' { param($q) $q.proposedName = 'gmsa-payrollx$'; $q.appShortName = 'payrollx' }) } | Should -Throw "*doesn't exist*"
    }
}

Describe 'Applying a change plan: the same write path, by its hash' {
    It 'a person outside a test domain is refused a gMSA''s change write (runBy pipeline); the pipeline sends it, and the re-read shows it' {
        $fake = New-Fake -Write
        $p = New-Plan (Get-Req 'REQ-2026-0406') $fake
        (Invoke-Apply $p 'Person' $fake).Results.Outcome | Should -Be @('Refused')
        $run = Invoke-Apply $p 'Pipeline' $fake
        $run.Results.Outcome | Should -Be @('Sent')
        $run.Results[0].Verified | Should -BeTrue
        @($fake.Extra.groups | Where-Object Name -EQ 'DL-gMSA-payroll-Hosts')[0].member | Should -Contain 'CN=PAY03,OU=Servers,DC=corp,DC=contoso,DC=example'
        @($fake.Calls | Where-Object Cmdlet -EQ 'Set-ADGroup') | Should -HaveCount 1
    }
    It 'setspn -S, setspn -D and the tag rewrite each land and are verified' {
        foreach ($id in 'REQ-2026-0408', 'REQ-2026-0409', 'REQ-2026-0410') {
            $fake = New-Fake -Write
            $run = Invoke-Apply (New-Plan (Get-Req $id) $fake) 'Pipeline' $fake
            @($run.Results | Where-Object Outcome -EQ 'Sent') | Should -HaveCount 1 -Because $id
            $run.Results[0].Verified | Should -BeTrue -Because $id
        }
        $fake = New-Fake -Write
        $null = Invoke-Apply (New-Plan (Get-Req 'REQ-2026-0410') $fake) 'Pipeline' $fake
        @($fake.Estate.ad.serviceAccounts | Where-Object SamAccountName -EQ 'gmsa-payroll$')[0].Description | Should -Match 'Tier=R1; .*Request=REQ-2026-0410'
    }
    It 'skips a write whose account changed after the plan was read' {
        $fake = New-Fake -Write
        $p = New-Plan (Get-Req 'REQ-2026-0406') $fake
        @($fake.Extra.groups | Where-Object Name -EQ 'DL-gMSA-payroll-Hosts')[0].member = @('CN=PAY01,OU=Servers,DC=corp,DC=contoso,DC=example')
        $run = Invoke-Apply $p 'Pipeline' $fake
        $run.Results.Outcome | Should -Be @('Skipped')
        $run.Results[0].Detail | Should -Match 'changed since the plan was reviewed'
    }
    It 'the fake''s setspn -S refuses an SPN another account holds, as setspn does' {
        $fake = New-Fake -Write
        { & $fake.Invoke 'setspn' @{ S = 'HTTP/reports.corp.contoso.example'; Account = 'gmsa-payroll$' } } | Should -Throw '*Duplicate SPN found*'
    }
    It 'the writer refuses a group that isn''t a retriever group, an empty one, and tags naming another request' {
        $fake = New-Fake -Write
        $w = New-NpiKrbWriter -TenantId $script:Tenant -Domain corp.contoso.example -AdInvoke $fake.Invoke
        $p = New-Plan (Get-Req 'REQ-2026-0406') $fake
        $a = @($p.actions | Where-Object Write)[0]
        $a.Params.Identity = 'CN=Domain Admins,CN=Users,DC=corp,DC=contoso,DC=example'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*retriever group*'
        $a = @((New-Plan (Get-Req 'REQ-2026-0406') $fake).actions | Where-Object Write)[0]; $a.Params.Replace.member = @()
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*empty retriever group*'
        $t = @((New-Plan (Get-Req 'REQ-2026-0410') $fake).actions | Where-Object Write)[0]; $t.RequestId = 'REQ-2026-0999'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $t -Plan $p } | Should -Throw '*tags name request*'
    }
    It 'the pipeline''s SPN and tag calls write only a gMSA, and the dMSA''s calls only a dMSA (WD-163, WD-185)' {
        $fake = New-Fake -Write
        $w = New-NpiKrbWriter -TenantId $script:Tenant -Domain corp.contoso.example -AdInvoke $fake.Invoke
        $p = New-Plan (Get-Req 'REQ-2026-0408') $fake
        $a = @($p.actions | Where-Object Write)[0]; $a.Params.Account = 'dmsa-billing$'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*krb-add-spn writes only a gMSA*'
        $t = @((New-Plan (Get-Req 'REQ-2026-0410') $fake).actions | Where-Object Write)[0]; $t.Call = 'krb-set-dmsa-tags'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $t -Plan $p } | Should -Throw '*krb-set-dmsa-tags writes only a dMSA*'
    }
    It 'the entry scripts build the plan and apply it, against the fixtures' {
        $out = Join-Path $script:Tmp 'entry'
        Push-Location $script:Kit
        try {
            $text = & ./Invoke-NpiKerberosChange.ps1 -RequestPath tests/fixtures/ch06/change/requests/REQ-2026-0408.json -AdStandardPath tests/fixtures/ch06/inputs/ad-standard.json -ProgramDatesPath tests/fixtures/ch03/inputs/program-dates.json -Cloud gcc -TenantId $script:Tenant -Domain corp.contoso.example -FixturePath tests/fixtures/ch06/change/estate.json -KerberosFixturePath tests/fixtures/ch06/change/ad-kerberos.json -AsOf 2026-11-28T12:00:00Z -OutputPath $out
            $text[0] | Should -Match '^REQ-2026-0408 AddSpn on gmsa-payroll\$: 1 write\(s\), SHA-256 [0-9a-f]{64}$'
            Join-Path $out 'manifest.json' | Should -Exist
            $sha = (Get-FileHash -Algorithm SHA256 (Join-Path $out 'change-plan.json')).Hash.ToLowerInvariant()
            $apply = & ./Invoke-NpiKerberosIslandAction.ps1 -PlanPath (Join-Path $out 'change-plan.json') -ApprovedSha256 $sha -RunAs Pipeline -FixturePath tests/fixtures/ch06/change/estate.json -KerberosFixturePath tests/fixtures/ch06/change/ad-kerberos.json -OutputPath (Join-Path $script:Tmp 'entry-apply') -Apply
            $apply[0] | Should -Be 'Apply as Pipeline: 1 Sent'
        } finally { Pop-Location }
    }
}

Describe 'Tier 0 objects: the pipeline''s, the assessment account''s and the help desk request pipeline''s own gMSAs and groups (WD-187, WD-188)' {
    BeforeAll {
        $script:T0 = 'OU=Tier 0 Service Accounts,DC=corp,DC=contoso,DC=example'
        function New-Std([string]$Tier0Ou) {
            $s = Get-Content $script:Std -Raw | ConvertFrom-Json -AsHashtable; $s.tier0ServiceAccountOu = $Tier0Ou
            $p = Join-Path $script:Tmp ("ad-standard-{0}.json" -f [guid]::NewGuid()); [IO.File]::WriteAllText($p, ($s | ConvertTo-Json)); $p
        }
        function New-Tier0Plan([string]$Tier0Ou, $Fake = (New-Fake)) {
            New-NpiKrbChangePlan -RequestPath (Get-Req 'REQ-2026-0406') -AdStandardPath (New-Std $Tier0Ou) -Reader (New-NpiKrbReader -AdInvoke $Fake.Invoke) -TenantId $script:Tenant -Domain corp.contoso.example -Cloud gcc -AsOf $script:AsOf -ProgramDatesPath $script:Dates
        }
    }
    It 'names the Tier 0 objects and anything in the Tier 0 OU, and nothing else' {
        foreach ($v in 'gmsa-msapipe$', 'gmsa-fmpassess$', "CN=DL-gMSA-msapipe-Hosts,$script:T0", 'CN=DL-gMSA-fmpassess-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example') { Test-NpiTier0Object -Value $v | Should -Match 'Tier 0 object' -Because $v }
        Test-NpiTier0Object -Value "CN=gmsa-other,$script:T0" -Tier0Ou $script:T0 | Should -Match 'in the Tier 0 OU'
        Test-NpiTier0Object -Value 'gmsa-payroll$' -Tier0Ou $script:T0 | Should -Be ''
        Test-NpiTier0Object -Value 'CN=DL-gMSA-payroll-Hosts,OU=Retriever Groups,DC=corp,DC=contoso,DC=example' -Tier0Ou $script:T0 | Should -Be ''
    }
    It 'refuses a Tier 0 OU that is, or sits inside or above, an OU the pipeline writes' {
        $sa = 'OU=Service Accounts,DC=corp,DC=contoso,DC=example'
        { Get-NpiTier0Ou -Settings @{ tier0ServiceAccountOu = $sa } -Others @($sa) } | Should -Throw '*its own OU*'
        { Get-NpiTier0Ou -Settings @{ tier0ServiceAccountOu = "OU=T0,$sa" } -Others @($sa) } | Should -Throw '*its own OU*'
        { Get-NpiTier0Ou -Settings @{ tier0ServiceAccountOu = 'CN=Users,DC=corp,DC=contoso,DC=example' } } | Should -Throw '*distinguished name*'
        Get-NpiTier0Ou -Settings @{ tier0ServiceAccountOu = $script:T0 } -Others @($sa) | Should -Be $script:T0
        Get-NpiTier0Ou -Settings @{} | Should -Be ''
    }
    It 'New-NpiKrbChangePlan refuses a change to the pipeline''s own gMSA, and to an account whose retriever group is in the Tier 0 OU' {
        $q = Edit-Req 'REQ-2026-0406' { param($q) $q.appShortName = 'msapipe'; $q.proposedName = 'gmsa-msapipe$' }
        { New-Plan $q } | Should -Throw '*gmsa-msapipe$ is a Tier 0 object*'
        { New-Tier0Plan 'OU=Groups,DC=corp,DC=contoso,DC=example' } | Should -Throw '*in the Tier 0 OU*'
    }
    It 'records the Tier 0 OU in the plan only when ad-standard.json names one, so plans without it hash as before' {
        @((New-Plan (Get-Req 'REQ-2026-0406')).adStandard.Keys) | Should -Not -Contain 'tier0ServiceAccountOu'
        (New-Tier0Plan $script:T0).adStandard.tier0ServiceAccountOu | Should -Be $script:T0
    }
    It 'the writer refuses any planned write that names a Tier 0 object or reaches into the Tier 0 OU' {
        $fake = New-Fake -Write
        $w = New-NpiKrbWriter -TenantId $script:Tenant -Domain corp.contoso.example -AdInvoke $fake.Invoke
        $p = New-Tier0Plan $script:T0 $fake
        $a = @($p.actions | Where-Object Write)[0]
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Not -Throw
        $a.Params.Identity = "CN=DL-gMSA-msapipe-Hosts,$script:T0"
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*DL-gMSA-msapipe-Hosts is a Tier 0 object*'
        $a.Params.Identity = "CN=DL-gMSA-payroll-Hosts,$script:T0"
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*in the Tier 0 OU*'
        $s = @((New-Plan (Get-Req 'REQ-2026-0408') $fake).actions | Where-Object Write)[0]; $s.Params.Account = 'gmsa-fmpassess$'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $s -Plan $p } | Should -Throw '*gmsa-fmpassess$ is a Tier 0 object*'
        $t = @((New-Plan (Get-Req 'REQ-2026-0410') $fake).actions | Where-Object Write)[0]; $t.Params.Identity = 'gmsa-msapipe$'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $t -Plan $p } | Should -Throw '*Tier 0 object*'
    }
    It 'New-NpiKrbGmsaPlan won''t create a Tier 0 gMSA or give a new one a Tier 0 retriever group' {
        $tags = 'SystemId=SYS-0900; Owner1=a@contoso.example; Owner2=b@contoso.example; Sponsor=c@contoso.example; Environment=prod; Tier=R3; EntraTarget=Undecided; Request=SP-REQ-1; Change=CHG-1'
        $common = @{ AdStandardPath = (Join-Path $script:Kit 'tests/fixtures/deploy/kerberos-production/ad-standard.json'); RequestId = 'SP-REQ-1'; ChangeRecord = 'CHG-1'; Tags = $tags
            TenantId = $script:Tenant; Domain = 'corp.contoso.example'; Cloud = 'gcc'; AsOf = $script:AsOf }
        { New-NpiKrbGmsaPlan @common -Name 'gmsa-msapipe$' -RetrieverGroupDn 'CN=DL-gMSA-msapipe-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example' } | Should -Throw '*Tier 0 object*'
        { New-NpiKrbGmsaPlan @common -Name 'gmsa-newapp$' -RetrieverGroupDn 'CN=DL-gMSA-fmpassess-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example' } | Should -Throw '*Tier 0 object*'
    }
    It 'Chapter 12 refuses a request for a Tier 0 account (NPI-STD-03) and wants the Tier 0 accounts and groups in the Tier 0 OU (NPI-STD-12, NPI-STD-17)' {
        $q = Edit-Req 'REQ-2026-0406' { param($q) $q.appShortName = 'msapipe'; $q.proposedName = 'gmsa-msapipe$' }
        $std = [pscustomobject]@{ Domain = 'corp.contoso.example'; ServiceAccountOu = 'OU=Service Accounts,DC=corp,DC=contoso,DC=example'; GroupOu = 'OU=Retriever Groups,DC=corp,DC=contoso,DC=example'; Tier0Ou = $script:T0; Path = ''; Sha256 = '' }
        $r = Test-NpiStdRequest -Requests @([pscustomobject]@{ File = 'requests/x.json'; Request = (Get-Content $q -Raw | ConvertFrom-Json -AsHashtable) }) -Standard $std -AsOf 2026-11-27
        @($r.Findings | Where-Object Rule -EQ 'NPI-STD-03').Issue | Should -Match 'Tier 0 object'
        @($r.Changes) | Should -HaveCount 0
        $acct = @{ name = 'gmsa-msapipe$'; objectClass = 'msDS-GroupManagedServiceAccount'; enabled = $true; 'msDS-ManagedPasswordInterval' = 30; KerberosEncryptionType = @('AES256'); ServicePrincipalNames = @(); memberOf = @()
            RestrictToOutboundAuthenticationOnly = $true; PrincipalsAllowedToRetrieveManagedPassword = @("CN=DL-gMSA-msapipe-Hosts,$script:T0"); distinguishedName = "CN=gmsa-msapipe,$script:T0" }
        $rec = Test-NpiStdReconciliation -Ad @($acct) -SailPoint @() -Register @() -Standard $std
        @($rec.Findings | Where-Object Rule -In 'NPI-STD-12', 'NPI-STD-17') | Should -HaveCount 0
        $acct.distinguishedName = 'CN=gmsa-msapipe,OU=Service Accounts,DC=corp,DC=contoso,DC=example'
        $acct.PrincipalsAllowedToRetrieveManagedPassword = @('CN=DL-gMSA-msapipe-Hosts,OU=Retriever Groups,DC=corp,DC=contoso,DC=example')
        $rec = Test-NpiStdReconciliation -Ad @($acct) -SailPoint @() -Register @() -Standard $std
        @($rec.Findings | Where-Object Rule -EQ 'NPI-STD-17').Issue | Should -Match 'Tier 0 account outside the Tier 0 OU'
        @($rec.Findings | Where-Object Rule -EQ 'NPI-STD-12').Issue | Should -Match 'could add a host'
        $other = @{} + $acct; $other.name = 'gmsa-payroll$'; $other.distinguishedName = "CN=gmsa-payroll,$script:T0"
        $rec = Test-NpiStdReconciliation -Ad @($other) -SailPoint @() -Register @() -Standard $std
        @($rec.Findings | Where-Object Rule -EQ 'NPI-STD-17').Issue | Should -Match 'holds only the pipeline'
    }
    It 'treats the help desk request pipeline''s gMSA and its group as Tier 0 too, by name, wherever they sit (WD-188)' {
        foreach ($v in 'gmsa-fmphelpdsk$', 'gmsa-fmphelpdsk', 'CN=gmsa-fmphelpdsk,OU=Service Accounts,DC=corp,DC=contoso,DC=example', 'CN=DL-gMSA-fmphelpdsk-Hosts,OU=Retriever Groups,DC=corp,DC=contoso,DC=example') { Test-NpiTier0Object -Value $v | Should -Match 'Tier 0 object' -Because $v }
        InModuleScope NpiKerberosIsland { Test-NpiKrbNameStandard -Name 'gmsa-fmphelpdsk$' -Target gMSA } | Should -BeNullOrEmpty -Because 'the name keeps to the standard''s 15 characters (WD-159, WD-173, WD-189)'
        $q = Edit-Req 'REQ-2026-0406' { param($q) $q.appShortName = 'fmphelpdsk'; $q.proposedName = 'gmsa-fmphelpdsk$' }
        { New-Plan $q } | Should -Throw '*gmsa-fmphelpdsk$ is a Tier 0 object*'
        $fake = New-Fake -Write
        $w = New-NpiKrbWriter -TenantId $script:Tenant -Domain corp.contoso.example -AdInvoke $fake.Invoke
        $p = New-Tier0Plan $script:T0 $fake
        $a = @($p.actions | Where-Object Write)[0]; $a.Params.Identity = 'CN=DL-gMSA-fmphelpdsk-Hosts,OU=Retriever Groups,DC=corp,DC=contoso,DC=example'
        { Assert-NpiKrbPlannedWrite -Writer $w -Action $a -Plan $p } | Should -Throw '*DL-gMSA-fmphelpdsk-Hosts is a Tier 0 object*'
        $tags = 'SystemId=SYS-0900; Owner1=a@contoso.example; Owner2=b@contoso.example; Sponsor=c@contoso.example; Environment=prod; Tier=R3; EntraTarget=Undecided; Request=SP-REQ-1; Change=CHG-1'
        $common = @{ AdStandardPath = (Join-Path $script:Kit 'tests/fixtures/deploy/kerberos-production/ad-standard.json'); RequestId = 'SP-REQ-1'; ChangeRecord = 'CHG-1'; Tags = $tags
            TenantId = $script:Tenant; Domain = 'corp.contoso.example'; Cloud = 'gcc'; AsOf = $script:AsOf }
        { New-NpiKrbGmsaPlan @common -Name 'gmsa-fmphelpdsk$' -RetrieverGroupDn 'CN=DL-gMSA-fmphelpdsk-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example' } | Should -Throw '*Tier 0 object*'
        { New-NpiKrbGmsaPlan @common -Name 'gmsa-newapp$' -RetrieverGroupDn 'CN=DL-gMSA-fmphelpdsk-Hosts,OU=Groups,DC=corp,DC=contoso,DC=example' } | Should -Throw '*Tier 0 object*'
        $std = [pscustomobject]@{ Domain = 'corp.contoso.example'; ServiceAccountOu = 'OU=Service Accounts,DC=corp,DC=contoso,DC=example'; GroupOu = 'OU=Retriever Groups,DC=corp,DC=contoso,DC=example'; Tier0Ou = $script:T0; Path = ''; Sha256 = '' }
        $r = Test-NpiStdRequest -Requests @([pscustomobject]@{ File = 'requests/x.json'; Request = (Get-Content $q -Raw | ConvertFrom-Json -AsHashtable) }) -Standard $std -AsOf 2026-11-27
        @($r.Findings | Where-Object Rule -EQ 'NPI-STD-03').Issue | Should -Match 'gmsa-fmphelpdsk\$ is a Tier 0 object'
        $acct = @{ name = 'gmsa-fmphelpdsk$'; objectClass = 'msDS-GroupManagedServiceAccount'; enabled = $true; 'msDS-ManagedPasswordInterval' = 30; KerberosEncryptionType = @('AES256'); ServicePrincipalNames = @(); memberOf = @()
            RestrictToOutboundAuthenticationOnly = $true; PrincipalsAllowedToRetrieveManagedPassword = @('CN=DL-gMSA-fmphelpdsk-Hosts,OU=Retriever Groups,DC=corp,DC=contoso,DC=example'); distinguishedName = 'CN=gmsa-fmphelpdsk,OU=Service Accounts,DC=corp,DC=contoso,DC=example' }
        $rec = Test-NpiStdReconciliation -Ad @($acct) -SailPoint @() -Register @() -Standard $std
        @($rec.Findings | Where-Object Rule -EQ 'NPI-STD-17').Issue | Should -Match 'Tier 0 account outside the Tier 0 OU'
        @($rec.Findings | Where-Object Rule -EQ 'NPI-STD-12').Issue | Should -Match 'could add a host'
    }
}
