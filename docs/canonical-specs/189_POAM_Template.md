---
title: "The Federal Modernization Program Plan of Action and Milestones (POA&M) Template"
subtitle: "Canonical Spec · FMP_189"
date: 2026-12-01
---

::: {.callout-note}
## Canonical the Federal Modernization Program Specification

**FMP_189** — status: **Current** — version: **1.2**

The workbook's recommended POA&M isn't a form someone fills in. It is an OSCAL document generated from the evidence, so this page points to the parts that define and produce it instead of repeating them.
:::

## Where each part lives

| Part | Where it is defined | What it holds |
|---|---|---|
| What an entry needs | [Book 14, Chapter 11: The plan of action and milestones](../books/b14-compliance/11-the-authorization-package.md#the-plan-of-action-and-milestones) | CA-5 and SP 800-37 Task A-6: the tasks, resources, milestones and scheduled completion dates, and the authorizing official's review |
| Dispositions | The same section's disposition table | Actionable drift and lapsed acceptance are `open`; a governed exception is `deviation-approved`; an item closes only on re-test evidence |
| The generator | [`examples/drift-pipeline/python/oscal_export.py`](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/python/oscal_export.py) and its [README section](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/README.md#oscal-output-first-slice) | Writes `assessment-results.json` and `poam.json` (OSCAL 1.2.3) from an evidence package, and validates both against NIST's pinned schemas |
| Accepted risk and the authorization decision | The acceptance register the generator reads (schema `examples/drift-pipeline/data/acceptance-register.schema.json`; a sample is `examples/drift-pipeline/oscal/tests/fixtures/acceptances.json`) | One entry per accepted finding: its reference, the finding's fingerprint, the date the acceptance expires and the decision it was granted under; and (`fmp-acceptances/2`) the system-level decision: type, date, the authorizing official's role, terms, residual risk, review frequency and next review |
| Which controls a check evidences | [`examples/drift-pipeline/data/check-controls.json`](https://github.com/WhalerMike/modernization-workbook/blob/main/examples/drift-pipeline/data/check-controls.json) | The validation kit's check IDs and tracks, mapped to SP 800-53 controls; a draft for the agency to review |
| Where a gap closes | [Book 13, Chapter 12: Three ways a gap closes](../books/b13-governance/12-governance-at-scale.md#three-ways-a-gap-closes) | Configuration, a compensating control or acceptance, and the gap closure register |

## The OSCAL fields the generator writes

Each failing finding becomes three linked OSCAL objects. The field names are OSCAL 1.2.3's; the properties carry the agency's own namespace (`https://agency.example.gov/ns/fmp` in the example), as Chapter 11 describes.

| OSCAL object | Fields the generator sets | Comes from |
|---|---|---|
| Observation | `title`, `methods` (`TEST`), `collected`, `props`: `fingerprint`, `check-id`, `severity`, `read-this-run` | The finding and the run time in the evidence package |
| Risk | `status`, `deadline`, `props`: `disposition`, `fingerprint`, and for a governed exception `acceptance-ref`, `acceptance-expires` and `authorization-decision` | The disposition rule; the deadline is the acceptance expiry, or the run date plus the due days (30 by default) |
| POA&M item | `uuid` (stable across runs, so an item keeps its history), `title`, `related-observations`, `related-risks`, `props`: `disposition`, `fingerprint`, `control-id` | The finding's fingerprint and the check-to-control map |
| Document metadata | `props`: `authorization-decision`, `authorization-type`, `authorization-decided`, `authorizing-official-role`, `authorization-review-frequency`, `authorization-next-review`, `authorization-review-overdue`, `residual-risk-level` | The decision in force on the run's date; `none-recorded` when the register holds none |
| Assessment results finding | `target`: `objective-id` | The SP 800-53A objective the check-to-control map declares for the control |

To produce and check one:

```bash
python examples/drift-pipeline/python/oscal_export.py export --package <evidence-dir>/<run-id> --acceptances <acceptances.json> --out out/oscal
python examples/drift-pipeline/python/oscal_export.py validate out/oscal/assessment-results.json out/oscal/poam.json
```

## What the agency adds

The generator writes what the evidence shows. The POA&M the authorizing official reviews also needs what no pipeline knows: the resources each item needs, the milestones between today and its deadline, and items from audits, independent reviews and earlier assessments ([Book 14, Chapter 11](../books/b14-compliance/11-the-authorization-package.md#illustrative-code)). A production pipeline merges those with the generated items by UUID. The workbook's recommended design keeps the acceptances in the register, never in the POA&M itself, so an acceptance can't outlive its expiry unnoticed. These are recommendations; the agency's authorizing official decides what the plan holds.
