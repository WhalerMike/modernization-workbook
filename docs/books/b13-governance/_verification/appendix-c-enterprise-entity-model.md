# Verification — Appendix C, The Enterprise Entity Model

Source: the owner's concept paper *Enterprise Entity and Identity Model* (uploaded to `InBox/FMW_Enterprise_Entity_Identity_Model.docx`, PR #962), restructured as Book 13 reference material on 2026-12-02 under the owner's decisions of that day (E1 to E5: an appendix rather than a canonical spec; [WD-191](../../../about/decision-register.md#wd-191); [WD-192](../../../about/decision-register.md#wd-192); one relationship vocabulary with the schema change later; communications services left out).

What changed from the source:
- "Endpoint" in its broad sense became "governed entity" (WD-192).
- The CMDB is a projection, not the authority, for applications and services (WD-191), matching Book 15, Chapter 07.
- The source's relationship list was merged with the evidence-map schema's seven kinds; owner is an attribute, not a relationship.
- The source's lifecycle list was mapped onto the existing class lifecycles instead of replacing them.
- The source's coverage estimates (75–85% and 50–60%) were dropped: no method supported them.
- Agency-specific examples were replaced with a neutral public-facing case service.

Verdicts: **verified** (the source says it); **carried** (from another workbook page, which carries its own verification); **design** (labelled *(design guidance)*).

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Each fact has one authoritative origin; the record holds the authority map | Intro; Authority | carried | Chapter 03; Book 00, Chapter 04 |
| 2 | Drift engine compares copies with authority; mismatch is a finding | Intro; Authority | carried | Chapter 06 |
| 3 | Copies are corrected upstream, never by hand edit | Terms; Authority | carried | Book 03, Chapter 04 |
| 4 | The CMDB is a projection; disagreement is a finding | Terms; Authority | carried | Book 15, Chapter 07; WD-191 |
| 5 | Endpoint's narrow senses: device, private endpoint | Terms | carried | Book 05; Book 08, Chapter 07 |
| 6 | Entity classes and their authorities | Entity classes | design; rows for people, devices and declared infrastructure carried from Chapter 03 | Chapter 03 and the linked books |
| 7 | M-19-17 asks agencies to manage the lifecycle of devices, non-person entities, RPA and AI and their credentials | Entity classes; Requirements | verified (carried from the M-19-17 crosswalk, IV Architecture 3, read Nov 2, 2026) | apc-m1917 |
| 8 | Minimum attributes | Minimum attributes | design | — |
| 9 | SP 800-128: some inventory elements, including unique identifiers, system association and owner, are entered by people | Minimum attributes; Requirements | verified (carried from Book 15, Chapter 07, c07-sp800128, read Oct 21, 2026) | apc-sp800128 |
| 10 | Four reconciliation rules | Authority | design, restating the linked chapters | — |
| 11 | Federated identifier crosswalk | Federated identifiers | design | — |
| 12 | Evidence join key: authoritative identity plus time | Federated identifiers | carried | Book 12, Chapter 02; Book 15, Chapter 07 |
| 13 | Universal lifecycle and the mapping to each class | Lifecycle | design | Book 03 Ch 08; NPI guide; Book 07 Ch 08; Book 18 Ch 02 |
| 14 | Evidence outlives the entity; retention per Chapter 13 | Lifecycle | carried | Chapter 13 |
| 15 | Evidence map: typed, directed, sourced, dated; basis observed/documented/planned/historical | Relationships | verified against `data/schemas/evidence-map.schema.json` | schema |
| 16 | The schema's seven kinds: reads, writes, feeds, calls, governs, replaces, contains; owner is an entity field | Relationships | verified against the schema | schema |
| 17 | Six added kinds | Relationships | design (in the schema and its check since PR 963) | `data/schemas/evidence-map.schema.json`; `scripts/check_evidence_maps.py` |
| 18 | Worked example: a public-facing case service | Service composition | design (illustrative) | — |
| 19 | CM-8, AC-2, SC-17, SA-9 mapped in Appendix A | Requirements | carried | Appendix A |
| 20 | SP 800-207: all data sources and computing services are resources; per-session access | Requirements | verified (carried from Book 04, Chapter 02, c02-sp800207, read Oct 20, 2026) | apc-sp800207 |
| 21 | Communications services not yet covered by a book | Out of scope | verified by search of `docs/books` on 2026-12-02 (SIP and telephony appear only in the network books, not as a pattern) | — |
