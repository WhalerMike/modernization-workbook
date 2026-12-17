# Verification — What a Federal DDI Platform Must Do (research)

File: `docs/books/explainers/ddi-platform-requirements.md`
Verified: 2026-10-29 (Moderate-civilian sweep). The page's earlier claims were checked on October 22, 2026 (see the page's Status and review section); this log covers the claims added or reframed on 2026-10-29.

Method:
- Civilian configuration sources (NIST SP 800-53 Rev. 5 CM-2 and CM-6 from NIST's OSCAL catalog; SP 800-70 Rev. 5 and the NCP page; the CIS Benchmarks list; AWS's FedRAMP and Services in Scope pages) come from the coordinator's fact pack, read 2026-10-29.
- Absence claims ("no CIS Benchmark for NIOS") rest on the CIS Benchmarks list as read 2026-10-29.

Verdicts: **verified** (the source says it); **inference** (labelled on the page); **design** (labelled *(design guidance)*); **reframed** (wording changed, no new fact).

## Claims log

| # | Claim (short) | Where | Verdict | Source |
|---|---|---|---|---|
| 1 | Before-you-buy evidence: the hardening guidance for the agency's CM-6 settings (CIS Benchmark, vendor hardening guide or NCP checklist); STIG optional (High only) | What it covers | verified | ddireq-cm6, ddireq-ncp |
| 2 | No CIS Benchmark for Infoblox NIOS, so its STIGs are the only product-specific checklists there | What it covers | verified (absence on the CIS list) | ddireq-cis |
| 3 | Deck slide 8 row "STIG" replaced by "Hardening guide"; slide 9 row relabelled "STIG (High only)" | Deck | reframed | — |
| 4 | Intro: "capabilities a platform must deliver to meet them" narrowed to "to support them" (supports-not-satisfies claim language); no source change | Intro | reframed | — |

## STIG wording, changed December 16, 2026

The page treated STIGs as "High only." It now says a Moderate agency can choose a STIG, a CIS Benchmark or another documented baseline. Source and verdicts: the log for [Book 12, Chapter 07](../../b12-security-operations/_verification/07-patch-configuration-and-baselines.md); approval: WD-155's note.
