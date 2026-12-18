#Requires -Version 7.1
# Pester 5: addresses and names, the sources, the attestation's checks, the quarter-to-quarter changes,
# the comparison with CISA's scope, and the evidence chain. Fictional Contoso fixtures, no network.
BeforeAll {
    Import-Module (Join-Path $PSScriptRoot '../powershell/CyberHygiene/CyberHygiene.psm1') -Force
    $script:Kit = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
    $script:Fx = Join-Path $Kit 'tests/fixtures'
    $script:Q3 = Invoke-CyhAttestation -SourcePath (Join-Path $Fx 'q3') -Quarter 2026-Q3 -OutputPath (Join-Path $TestDrive 'q3') -AsOf 2026-09-21T15:00:00Z
    $script:Q4Args = @{
        SourcePath = (Join-Path $Fx 'q4'); AzureRegisterPath = (Join-Path $Fx 'q4-azure-register.json'); Quarter = '2026-Q4'
        PreviousPath = (Join-Path $TestDrive 'q3/attestation.csv'); CisaScopePath = (Join-Path $Fx 'inputs/cisa-scope.csv')
        ChangeReasonsPath = (Join-Path $Fx 'inputs/change-reasons.csv'); AsOf = '2026-12-18T15:00:00Z'
    }
    $script:Q4 = Invoke-CyhAttestation @Q4Args -OutputPath (Join-Path $TestDrive 'q4')
    function script:Rules($r) { @($r.Findings | ForEach-Object { "$($_.rule) $($_.value)" }) }
    function script:New-Source([string[]]$Lines) {
        $d = Join-Path $TestDrive ("src-" + [guid]::NewGuid().ToString('n').Substring(0, 8))
        New-Item -ItemType Directory -Path $d | Out-Null
        Set-Content -LiteralPath (Join-Path $d 'source.csv') -Value (@('type,value,owner,source,hosting,system,notes') + $Lines)
        $d
    }
    function script:Attest([string[]]$Lines) {
        Invoke-CyhAttestation -SourcePath (New-Source $Lines) -Quarter 2026-Q4 -OutputPath (Join-Path $TestDrive ("out-" + [guid]::NewGuid().ToString('n').Substring(0, 8))) -AsOf 2026-12-18T15:00:00Z
    }
}

Describe 'Addresses and names' {
    It 'reads IPv4 and IPv6 addresses and ranges in canonical form' {
        (ConvertTo-CyhNetwork '192.0.2.33').Canonical | Should -Be '192.0.2.33'
        (ConvertTo-CyhNetwork '192.0.2.0/28').Canonical | Should -Be '192.0.2.0/28'
        (ConvertTo-CyhNetwork '2001:DB8:40:0::/48').Canonical | Should -Be '2001:db8:40::/48'
    }
    It 'refuses what is not an address or range' {
        foreach ($v in '203.0.113.256', '10', '10.1', '192.0.2.1/33', '192.0.2.1/24', 'example', '') { ConvertTo-CyhNetwork $v | Should -BeNullOrEmpty -Because $v }
    }
    It 'tells a contained network from one outside' {
        Test-CyhNetworkContains -Outer (ConvertTo-CyhNetwork '192.0.2.0/28') -Inner (ConvertTo-CyhNetwork '192.0.2.9') | Should -BeTrue
        Test-CyhNetworkContains -Outer (ConvertTo-CyhNetwork '192.0.2.0/28') -Inner (ConvertTo-CyhNetwork '192.0.2.16') | Should -BeFalse
        Test-CyhNetworkContains -Outer (ConvertTo-CyhNetwork '2001:db8:40::/48') -Inner (ConvertTo-CyhNetwork '2001:db8:40:7::1') | Should -BeTrue
        Test-CyhNetworkContains -Outer (ConvertTo-CyhNetwork '192.0.2.0/28') -Inner (ConvertTo-CyhNetwork '2001:db8::1') | Should -BeFalse
    }
    It 'knows private and shared space is not public' {
        foreach ($v in '10.20.0.5', '172.16.4.0/24', '192.168.1.1', '100.64.0.1', '127.0.0.1', 'fd00::1', 'fe80::1', '224.0.0.1') { Test-CyhPublic (ConvertTo-CyhNetwork $v) | Should -BeFalse -Because $v }
        Test-CyhPublic (ConvertTo-CyhNetwork '203.0.113.10') | Should -BeTrue
    }
    It 'lowercases names and refuses bad ones' {
        ConvertTo-CyhName 'Portal.Contoso.Example.' | Should -Be 'portal.contoso.example'
        foreach ($v in 'contoso', '-bad.example', 'a..example', 'has space.example') { ConvertTo-CyhName $v | Should -BeNullOrEmpty -Because $v }
    }
}

Describe 'The sources' {
    It 'reads every CSV in the folder and the Azure register' {
        $rows = Import-CyhSources -SourcePath (Join-Path $Fx 'q4') -AzureRegisterPath (Join-Path $Fx 'q4-azure-register.json')
        @($rows).Count | Should -Be 14
        @($rows | Where-Object source -EQ 'azure-register' | Where-Object type -EQ 'ip').Value | Should -Be @('203.0.113.10', '203.0.113.20', '203.0.113.30')
        @($rows | Where-Object type -EQ 'hostname' | Where-Object hosting -EQ 'provider-shared').Count | Should -Be 2
    }
    It 'skips the register''s PaaS rows, which have no address' {
        @(Import-CyhSources -SourcePath (Join-Path $Fx 'q4') -AzureRegisterPath (Join-Path $Fx 'q4-azure-register.json') | Where-Object system -EQ 'stcareersweb').Count | Should -Be 0
    }
    It 'refuses a file without the template''s columns' {
        $d = Join-Path $TestDrive 'badcols'; New-Item -ItemType Directory -Path $d | Out-Null
        Set-Content -LiteralPath (Join-Path $d 'x.csv') -Value @('address,team', '192.0.2.1,net')
        { Import-CyhSources -SourcePath $d } | Should -Throw '*templates/exposed-scope.template.csv*'
    }
    It 'drops a template placeholder row left in a file' {
        @(Import-CyhSources -SourcePath (New-Source @('<ip | domain | hostname>,<address or CIDR range or domain or host name>,<owner>,<s>,<h>,<sys>,<n>', 'ip,192.0.2.1,net,fw,agency,,'))).Count | Should -Be 1
    }
}

Describe 'The previous quarter' {
    It 'lists six addresses and ranges and three domains with no findings' {
        $Q3.Counts.addresses | Should -Be 6
        $Q3.Counts.domains | Should -Be 3
        @($Q3.Findings).Count | Should -Be 0
        $Q3.Result | Should -Be 'Pass'
    }
}

Describe 'This quarter' {
    It 'lists the addresses in order, IPv4 before IPv6, then the domains' {
        $Q4.List.value | Should -Be @('192.0.2.0/28', '192.0.2.33', '198.51.100.64', '203.0.113.10', '203.0.113.20', '203.0.113.30', '2001:db8:40::/48', 'contoso-benefits.example', 'contoso-careers.example', 'contoso.example')
    }
    It 'leaves the provider-shared address out and says so' {
        $Q4.List.value | Should -Not -Contain '198.51.100.200'
        Rules $Q4 | Should -Contain 'CYH-05 198.51.100.200'
    }
    It 'finds every host name under an agency-owned domain' {
        $Q4.Counts.hostnamesChecked | Should -Be 3
        Rules $Q4 | Should -Not -Match '^CYH-06'
    }
    It 'lists three additions and two removals, with their reasons' {
        @($Q4.Changes | Where-Object change -EQ 'Added').value | Should -Be @('contoso-careers.example', '198.51.100.64', '203.0.113.30')
        @($Q4.Changes | Where-Object change -EQ 'Removed').value | Should -Be @('oldprogram.example', '192.0.2.40')
        ($Q4.Changes | Where-Object value -EQ '192.0.2.40').changeTicket | Should -Be 'CHG-0420'
    }
    It 'warns about the addition with no reason and the third-party address' {
        @($Q4.Findings | Where-Object severity -EQ 'Warn' | ForEach-Object { "$($_.rule) $($_.value)" }) | Should -Be @('CYH-09 198.51.100.64', 'CYH-10 198.51.100.64')
    }
    It 'shows what this update adds to CISA''s scope, and compares domains only when the scope lists them' {
        @($Q4.Findings | Where-Object rule -EQ 'CYH-08').value | Should -Be @('198.51.100.64', '2001:db8:40::/48', '203.0.113.30')
    }
    It 'doesn''t warn about a scanned address whose removal is recorded with a reason' {
        Rules $Q4 | Should -Not -Contain 'CYH-07 192.0.2.40'
    }
    It 'is ready for review: no Fail' {
        $Q4.Result | Should -Be 'Pass'
        $Q4.Counts.fail | Should -Be 0
    }
    It 'writes the six files and a manifest that hashes the inputs' {
        $m = Read-CyhJson -Path (Join-Path $TestDrive 'q4/manifest.json')
        @($m.files.Keys) | Should -Be @('attestation.csv', 'changes.csv', 'findings.csv', 'findings.json', 'summary.md')
        $m.inputs.Keys | Should -Contain 'q4-azure-register.json'
        $m.inputs['cisa-scope.csv'] | Should -Match '^[0-9a-f]{64}$'
        $m.quarter | Should -Be '2026-Q4'
    }
    It 'leaves the approval to a person' {
        Get-Content -Raw (Join-Path $TestDrive 'q4/summary.md') | Should -Match 'Approved by \(name and role\): <name>'
    }
}

Describe 'Each check' {
    It 'fails a row with no owner' {
        $r = Attest @('ip,192.0.2.1,,fw,agency,,')
        Rules $r | Should -Contain 'CYH-01 192.0.2.1'
        $r.Result | Should -Be 'Fail'
    }
    It 'fails an invalid value and an unknown type' {
        Rules (Attest @('ip,203.0.113.256,net,fw,agency,,', 'url,https://contoso.example,web,x,agency,,')) | Should -Be @('CYH-02 203.0.113.256', 'CYH-02 https://contoso.example')
    }
    It 'fails one value with two owners, and merges one value with one owner' {
        $r = Attest @('ip,192.0.2.1,net,fw,agency,,', 'ip,192.0.2.1,cloud,azure,agency,,', 'ip,192.0.2.2,net,fw,agency,,', 'ip,192.0.2.2,net,ipam,agency,,')
        Rules $r | Should -Be @('CYH-03 192.0.2.1')
        ($r.List | Where-Object value -EQ '192.0.2.2').sources | Should -Be 'fw; ipam'
    }
    It 'fails private space and leaves it out of the list' {
        $r = Attest @('ip,10.20.0.5,net,fw,agency,,')
        Rules $r | Should -Be @('CYH-04 10.20.0.5')
        @($r.List).Count | Should -Be 0
    }
    It 'fails a host name no listed domain covers' {
        $r = Attest @('domain,contoso.example,dns,reg,agency,,', 'hostname,www.contoso.example,web,x,agency,,', 'hostname,portal.fabrikam.example,web,x,provider-shared,,')
        Rules $r | Should -Be @('CYH-06 portal.fabrikam.example')
    }
    It 'warns when CISA scans something no source lists' {
        $d = New-Source @('ip,192.0.2.1,net,fw,agency,,')
        $s = Join-Path $d 'scope.txt'; Set-Content -LiteralPath $s -Value @('value', '192.0.2.1', '192.0.2.99')
        $r = Invoke-CyhAttestation -SourcePath (Join-Path $d 'source.csv') -Quarter 2026-Q4 -OutputPath (Join-Path $TestDrive 'scope') -CisaScopePath $s -AsOf 2026-12-18T15:00:00Z
        Rules $r | Should -Be @('CYH-07 192.0.2.99')
    }
    It 'counts an address inside a scoped range as scanned' {
        $d = New-Source @('ip,192.0.2.5,net,fw,agency,,')
        $s = Join-Path $d 'scope.txt'; Set-Content -LiteralPath $s -Value @('value', '192.0.2.0/28')
        Rules (Invoke-CyhAttestation -SourcePath (Join-Path $d 'source.csv') -Quarter 2026-Q4 -OutputPath (Join-Path $TestDrive 'inrange') -CisaScopePath $s -AsOf 2026-12-18T15:00:00Z) | Should -BeNullOrEmpty
    }
    It 'refuses a quarter that isn''t written yyyy-Qn' {
        { Invoke-CyhAttestation -SourcePath (New-Source @('ip,192.0.2.1,net,fw,agency,,')) -Quarter 'Q4 2026' -OutputPath (Join-Path $TestDrive 'badq') } | Should -Throw
    }
}

Describe 'Evidence' {
    BeforeAll {
        $script:Ev = Join-Path $TestDrive 'evidence'
        $script:E1 = Write-CyhEvidence -EvidencePath $Ev -RunPath (Join-Path $TestDrive 'q3') -AsOf 2026-09-22T15:00:00Z
        $script:E2 = Write-CyhEvidence -EvidencePath $Ev -RunPath (Join-Path $TestDrive 'q4') -AsOf 2026-12-19T15:00:00Z
    }
    It 'records each quarter with BOD 26-04 action 4.2, its controls and KSIs' {
        $E2.Sequence | Should -Be 2
        $E2.Result | Should -Be 'Pass'
        $E2.Controls | Should -Be @('AU-9', 'CA-7', 'CM-8', 'RA-5', 'SC-7')
        $E2.Ksis | Should -Contain 'KSI-PIY-GIV'
        (Read-CyhJson -Path $E2.Record).directives.id | Should -Be 'BOD-26-04-4.2'
    }
    It 'chains the records and passes the quarterly package' {
        $rows = Test-CyhEvidence -EvidencePath $Ev -Package quarterly -Quarter 2026-Q4
        @($rows | Where-Object Status -EQ 'Fail').Count | Should -Be 0
        ($rows | Where-Object Check -EQ 'CHAIN').Detail | Should -Be '2 records, chain unbroken'
    }
    It 'fails the package for a quarter with no attestation' {
        (Test-CyhEvidence -EvidencePath $Ev -Package quarterly -Quarter 2027-Q1 | Where-Object Check -EQ 'STEP-ATTEST').Status | Should -Be 'Fail'
    }
    It 'records a list with Fail findings as Fail, and it never counts' {
        $bad = Attest @('ip,192.0.2.1,,fw,agency,,')
        $evFail = Join-Path $TestDrive 'evidence-fail'
        (Write-CyhEvidence -EvidencePath $evFail -RunPath $bad.OutputPath -AsOf 2026-12-19T15:00:00Z).Result | Should -Be 'Fail'
        (Test-CyhEvidence -EvidencePath $evFail -Package quarterly -Quarter 2026-Q4 | Where-Object Check -EQ 'STEP-ATTEST').Status | Should -Be 'Fail'
    }
    It 'refuses to record a folder edited after the run' {
        $d = Join-Path $TestDrive 'q4-edited'; Copy-Item -Recurse (Join-Path $TestDrive 'q4') $d
        Add-Content -LiteralPath (Join-Path $d 'attestation.csv') -Value '"ip","192.0.2.250","x","agency","",""'
        (Test-CyhRunFolder -Path $d).Detail | Should -Be 'attestation.csv changed'
    }
    It 'catches a file changed in the evidence folder' {
        $evCopy = Join-Path $TestDrive 'evidence-tamper'; Copy-Item -Recurse $Ev $evCopy
        $f = Get-ChildItem -Recurse -LiteralPath (Join-Path $evCopy 'runs') -Filter attestation.csv | Select-Object -First 1
        Add-Content -LiteralPath $f.FullName -Value 'x'
        $rows = Test-CyhEvidence -EvidencePath $evCopy
        ($rows | Where-Object Check -EQ 'SUMS').Status | Should -Be 'Fail'
        ($rows | Where-Object Check -EQ 'CHAIN').Status | Should -Be 'Fail'
    }
}
