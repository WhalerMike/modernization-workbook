# Privileged Access learning path, Module 1: Inventory every privileged assignment

**Deck name: Training_PA_Module_1.** The narrated deck for [Module 1: Inventory every privileged assignment](../../docs/training/privileged-access/01-privileged-inventory.md), in the [Privileged Access learning path](../../docs/training/privileged-access/index.md). It teaches the module the way Microsoft Learn does: the learning objectives, the concepts, **Try it** slides with the real Lab 1 commands and output, Lab 2, the federal requirement and the evidence an ISSO keeps, a two-question knowledge check, and the summary and the next module. It is built with the shared kit in [`../_build/`](../_build/README.md) and the training decks' helpers in [`../training-ms-automation-module-1/shared.js`](../training-ms-automation-module-1/shared.js). This folder sits outside `docs/`, so the site doesn't render it.

| Part | Covers |
|---|---|
| Introduction | Title; why an active-only list stops being an inventory; learning objectives and prerequisites |
| Concepts | Learn's four kinds of assignment, the route through a PRV group and the tier from `tiers.json`; what Learn's sample for role assignments leaves out; the reader and the rows; the findings (PA-INV-01 to PA-INV-09) |
| Lab | Try it: Lab 1 steps 1 to 6: Learn's samples and the five read permissions, the inventory run, the ten findings, the reader's two refusals and the tests; Lab 2 in a test tenant (not run by the authors) |
| Check and summary | The federal requirement (AC-2, AC-6(5), MS.AAD.7.4v1, AU-9, CM-3(2)) and the evidence for Gate 0; two knowledge-check questions with answers; the summary and the next module |

| File | Use |
|---|---|
| `Training_PA_Module_1.pptx` | The deck: 15 narrated slides (the title and 14 content slides in Why, What, Who and How order), then a backup section with the sources |
| `Training_PA_Module_1_Narrated.vtt` | The video's caption track; the Watch page and the module page read it from here, and `scripts/generate_video_manifest.py` lists the video because it is here |
| `Training_PA_Module_1_Narration_Script.md` | The spoken narration, slide by slide (about 2,300 words) |
| `narration_Training_PA_Module_1/` | `durations.json`, `sentences.json` and the per-slide caption tracks (the MP3s are on the edition's Release, not in git) |
| `build.js` | The slides and their notes |

The MP4 is on the videos Release, and the [module page](../../docs/training/privileged-access/01-privileged-inventory.md) links the video. The narrated deck and the plain deck are on the edition 2026.11.5 Release. The narration runs about 13 minutes. Re-recorded on December 5, 2026, after the cleanup brought the slides and narration in line with the pages (#981).

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `FIT=1 node presentations/training-pa-module-1/build.js presentations/training-pa-module-1/Training_PA_Module_1.pptx`. Then `narrate.py` and `captions.py`, and on a workstation where PowerPoint is free, `qa_export.ps1`, `build_narrated.ps1` and `export_mp4.ps1`, as in the kit's README. The build runs the shared checks: title length and uniqueness, Sources length, and overflow warnings, including the code panel's width and height.

## Notes and sourcing

Each slide's speaker notes are the narration, then a `Workbook:` reference to the module's units, which isn't spoken. Every fact on a slide comes from the module page, the learning path's [verification log](../../docs/training/privileged-access/_verification/learning-path.md), or the code, configuration and fixtures in [`examples/privileged-access`](../../examples/privileged-access/README.md); the deck adds none. When the narration attributes a fact or a rule, it names the original source the workbook footnotes for it (Microsoft Learn, NIST SP 800-53, CISA's BOD 25-01 and the ScubaGear baseline, OMB, FedRAMP), or says plainly that it is the workbook's design guidance or the kit's behavior; each slide's Sources line and the backup section list those sources. The **Try it** output is what the commands printed on November 3, 2026, run with PowerShell 7.6.9 and Pester 5.9.0 in a scratch copy of `examples/`, outside the repository; it matched the kit captures in [`data/kit-captures/pa/`](../../data/kit-captures/pa). Long commands are wrapped, and some output is trimmed or shortened, with "..." marking each cut, as the slides say. The example code is illustrative and tested against fixtures and a fake, not run against a production tenant.
