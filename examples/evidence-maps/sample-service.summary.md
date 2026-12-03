<!-- generated from sample-service.yml by scripts/check_evidence_maps.py; do not hand-edit -->

# Sample public-facing case service — evidence map summary

Map `FMP-EM-SAMPLE-SERVICE`, as of 2026-12-02. 14 entities, 15 relationships (15 current), 1 open question(s).

## Master records, ranked by what depends on them

Incoming current reads, writes, feeds and calls. Outside exchanges are counted separately because the agency can't change them alone.

| Rank | Master record | Incoming | From outside exchanges | Assumed | Governed by |
|---:|---|---:|---:|---:|---|
| 1 | Case database | 2 | 0 | 0 | — |

## Dependency inputs per system

The inputs Chapter 02's dependency score is computed from. The confidence is the weakest among the system's current links.

| System | Type | Depends on | Depended on by | Outside exchanges involved | Assumed share | Weakest confidence |
|---|---|---:|---:|---:|---:|---|
| Case management application | application | 2 | 1 | 0 | 0% | measured |
| Case web front end | application | 1 | 0 | 0 | 0% | measured |

## Outside exchanges and agreement terms

None on this map.

## Open questions

| Question | About | Owner | Asked | Answered |
|---|---|---|---|---|
| Can cases still be opened if the address-validation API is down, or does the service stop? | R-CASE-ADDRESS | Service owner, case operations | 2026-11-20 | open |
