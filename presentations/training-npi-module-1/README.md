# Non-Person Identity learning path, Module 1: Inventory every non-person identity

**Deck name: Training_NPI_Module_1.** The narrated deck for [Module 1: Inventory every non-person identity](../../docs/training/non-person-identity/01-inventory.md), in the [Non-Person Identity learning path](../../docs/training/non-person-identity/index.md). It teaches the module the way Microsoft Learn does: the learning objectives, the concepts, **Try it** slides with the real Lab 1 commands and output, Lab 2, the federal requirement and the evidence an ISSO keeps, a two-question knowledge check, and the summary. It is built with the shared kit in [`../_build/`](../_build/README.md) and the training decks' helpers in [`../training-ms-automation-module-1/shared.js`](../training-ms-automation-module-1/shared.js). This folder sits outside `docs/`, so the site doesn't render it.

| Part | Covers |
|---|---|
| Introduction | Title; why the inventory is always larger than you think; learning objectives and prerequisites |
| Concepts | What Gate G1 asks for (the guide's Step 1, 1a to 1f); the register's reads; the reader's five rules and why it holds Directory.Read.All; risk, the candidate target, stale leads and the Data Platform hand-off; the findings (NPI-INV-01 to -09) |
| Lab | Try it: Lab 1 steps 1 to 7: Learn's samples and the permissions, the inventory run and its eight HIGH-risk rows, the reader's refusals and the hand-off, and the tests; Lab 2 in a test tenant (not run by the authors) |
| Check and summary | The federal requirement (CM-8, AC-2, IA-4, AC-6(5), IA-5, AC-6, AU-9 and SI-7) and evidence; two knowledge-check questions with answers; the summary and the next module |

| File | Use |
|---|---|
| `Training_NPI_Module_1.pptx` | The deck: 15 narrated slides (the title and 14 content slides in Why, What, Who and How order), then a backup section with the sources |
| `Training_NPI_Module_1_Narrated.vtt` | The video's caption track; the Watch page and the module page read it from here, and `scripts/generate_video_manifest.py` lists the video because it is here |
| `Training_NPI_Module_1_Narration_Script.md` | The spoken narration, slide by slide (about 2,100 words) |
| `narration_Training_NPI_Module_1/` | `durations.json`, `sentences.json` and the per-slide caption tracks (the MP3s are on the edition's Release, not in git) |
| `build.js` | The slides and their notes |

The MP4 is on the videos Release, and the [module page](../../docs/training/non-person-identity/01-inventory.md) links the video. The narrated deck and the plain deck are on the edition 2026.11.5 Release. The narration runs about 13 minutes. Slide 4 was re-recorded on November 24, 2026, when the guide named VK-NPI-10 for G1's AWS GovCloud (US) and OCI identities; the other clips are unchanged. Re-recorded on December 5, 2026, after the cleanup brought the slides and narration in line with the pages (#981).

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `FIT=1 node presentations/training-npi-module-1/build.js presentations/training-npi-module-1/Training_NPI_Module_1.pptx`. Then `narrate.py` and `captions.py`, and on a workstation where PowerPoint is free, `qa_export.ps1`, `build_narrated.ps1` and `export_mp4.ps1`, as in the kit's README. The build runs the shared checks: title length and uniqueness, Sources length, and overflow warnings, including the code panel's width and height.

## Notes and sourcing

Each slide's speaker notes are the narration, then a `Workbook:` reference to the module's units, which isn't spoken. Every fact on a slide comes from the module page, the learning path's [verification log](../../docs/training/non-person-identity/_verification/learning-path.md), the guide and workbook sections the module sends the learner to, or the code, configuration and fixtures in [`examples/non-person-identity`](../../examples/non-person-identity/README.md) (Invoke-NpiInventory.ps1, powershell/NpiCore and NpiInventory, config/calls.json and register.json, tests/fixtures/estate.json); the deck adds none. The **Try it** output is what the commands printed on November 3, 2026, run with PowerShell 7 and Pester 5 in a scratch copy of `examples/non-person-identity`, with `examples/third_party` and `examples/drift-pipeline` beside it, outside the repository. Long commands are wrapped with a trailing backslash, and output is trimmed, with "..." marking each cut, as the slides say. The module's labels carry over: design guidance, and Lab 2 not run by the authors. The example code is illustrative and tested against fixtures, not proven against a live tenant.
