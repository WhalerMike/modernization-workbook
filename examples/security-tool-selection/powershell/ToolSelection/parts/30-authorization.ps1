# Chapter 03: the shortlist against the FedRAMP Marketplace.

function Invoke-TsAuthorization {
    <#
    .SYNOPSIS
        Checks the shortlist (inputs.candidates) against the snapshot's FedRAMP listings: the ID is listed, the
        offering is the one being bought, the status is FedRAMP Certified, and the class is C (Moderate), or D
        with the boundary treatment documented. Another status needs a note that it was flagged to the
        authorizing official. Software the agency runs itself has no listing.
    .EXAMPLE
        Invoke-TsAuthorization -Settings $s -SnapshotPath out/snapshot -OutputPath out/authorization -AsOf 2026-12-15T12:00:00Z
    #>
    [CmdletBinding()]
    param([Parameter(Mandatory)][hashtable]$Settings, [Parameter(Mandatory)][string]$SnapshotPath, [Parameter(Mandatory)][string]$OutputPath, [Parameter(Mandatory)][string]$AsOf)
    $fr = (Read-TsSnapshot -Path $SnapshotPath).fedramp
    $all = @(Get-TsCandidate -Settings $Settings -All)
    $out = New-TsRunFolder -OutputPath $OutputPath
    $rows = [Collections.Generic.List[object]]::new(); $table = [Collections.Generic.List[object]]::new()
    $keep = @($all | Where-Object { $_.disposition -eq 'keep' })
    $roles = @($keep | ForEach-Object role)
    $short = @(foreach ($r in 'owned', 'current') { if ($r -notin $roles -and 'owned-and-current' -notin $roles) { $r } })
    $count = $keep.Count -ge 2 -and $keep.Count -le 4
    $rows.Add((New-TsCheck -Id 'LIST' -Status $(if ($short.Count -or -not $count) { 'Fail' } else { 'Pass' }) -Subject 'Shortlist' -Detail $(if ($short.Count) { "no candidate has the role: $($short -join ', ')" } elseif (-not $count) { "$($keep.Count) candidate(s); a pilot needs two to four" } else { "$($keep.Count) candidates, with the owned tool and today's tool" })))
    foreach ($c in $all) {
        $note = "$($c.note)".Trim()
        if ($c.disposition -ne 'keep') {
            $rows.Add((New-TsCheck -Id $c.id -Status $(if ($note) { 'Info' } else { 'Fail' }) -Subject $c.tool -Detail $(if ($note) { "dropped: $note" } else { 'dropped with no reason recorded' })))
            continue
        }
        if ($c.hosting -eq 'on-premises') {
            $rows.Add((New-TsCheck -Id $c.id -Status Info -Subject $c.tool -Detail 'runs on the agency''s own servers: no FedRAMP listing; assessed in the agency''s own authorization'))
            continue
        }
        $id = "$($c.fedrampId)".Trim()
        $l = @($fr.listings | Where-Object { $_.id -eq $id }) | Select-Object -First 1
        if (-not $id) { $st = 'Fail'; $d = 'no FedRAMP ID recorded' }
        elseif (-not $l) { $st = 'Fail'; $d = "$id isn't in the Marketplace data" }
        else {
            $st = 'Pass'; $d = "$($l.id), $($l.status), $($l.class)"
            if ("$($c.offering)".Trim() -ne $l.offering) { $st = 'Fail'; $d += "; the ID belongs to '$($l.offering)', not '$($c.offering)'" }
            elseif ($l.status -ne 'FedRAMP Certified') {
                if ($note) { $st = 'Warn'; $d += "; flagged: $note" } else { $st = 'Fail'; $d += '; not certified, and not flagged to the authorizing official' }
            }
            elseif ($l.class -eq 'Class D') {
                if ($note) { $d += "; boundary: $note" } else { $st = 'Fail'; $d += '; document the boundary treatment for a Moderate system' }
            }
            elseif ($l.class -ne 'Class C') { $st = 'Fail'; $d += '; below Class C (Moderate)' }
            $table.Add([pscustomobject][ordered]@{ Candidate = $c.id; FedrampId = $l.id; Offering = $l.offering; Status = $l.status; Class = $l.class; ReadOn = $fr.readOn; DataChanged = $fr.dataChanged })
        }
        $rows.Add((New-TsCheck -Id $c.id -Status $st -Subject $c.tool -Detail $d))
    }
    Write-TsCsv -Path (Join-Path $out 'fedramp-status.csv') -Rows $table.ToArray() -Columns Candidate, FedrampId, Offering, Status, Class, ReadOn, DataChanged
    Complete-TsRun -Task authorization -Rows $rows.ToArray() -OutputPath $out -AsOf $AsOf -Settings $Settings -SnapshotPath $SnapshotPath
}
