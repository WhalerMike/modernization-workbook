# Building Information Protection, Chapter 09 — Deploying to Test and Production: narrated tour

**Deck name: DW_IP_09_Deploying_Test_Production.** A narrated tour of [Chapter 09 — Deploying to Test and Production](../../docs/project-plans/developer-workbooks/information-protection/09-deploying-to-test-and-production.md) in the developer workbook *Building Information Protection*. **The chapter has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in chapter mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the chapter footnotes each slide cites (`cite`) |
| `DW_IP_09_Deploying_Test_Production.pptx` | The deck, built from `build.js`: fifteen narrated slides (the title and the content slides in Why, What, Who and How order), then a backup section with the chapter's footnotes in full. Not committed; it joins an edition's Release |
| `DW_IP_09_Deploying_Test_Production_Narrated.pptx` | The self-running edition: narration audio and a caption track on every slide, backup section dropped. Not committed; it joins an edition's Release |
| `DW_IP_09_Deploying_Test_Production_Narrated.mp4` | The video, about 9 minutes, on the [videos release](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_09_Deploying_Test_Production_Narrated.mp4) |
| `DW_IP_09_Deploying_Test_Production_Narrated.vtt` | The video's caption track |
| `DW_IP_09_Deploying_Test_Production_Narration_Script.md` | The spoken narration, slide by slide (about 1,290 words) |

**Recorded December 5, 2026.** The narration audio, caption track, script, narrated deck and video are built from these sources, and the [Watch page](../../docs/presentations/watch.md) lists the video.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/dw-ip-09-deploying-test-production/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `python presentations/_build/a11y_check.py presentations/dw-ip-09-deploying-test-production/DW_IP_09_Deploying_Test_Production.pptx`, `scripts/check_ksi_pairs.py` and `scripts/check_neutrality.py` passed on the December 3 build (about 8.6 minutes of narration, 4 of 4 footnotes cited).

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part for a presenter, the chapter footnotes the slide relies on, in full, and the sections it draws on. Every fact comes from the chapter and the sources it footnotes (Microsoft Learn's pages on app-only authentication, the Exchange Online PowerShell module, the AIPService module and Get-ConnectionInformation); the deck adds none. The narration names each source by its original and each book by its title. Lab 1 uses stand-ins, as the chapter's does: its slides show the kit's real output (`data/kit-captures/ip/09-3.txt` and `09-4.txt`), the settings template and the runbook's tests run with stand-in modules and a fixture tenant. Nothing in the chapter has been run against a live tenant. The chapter's labels carry over: the code is illustrative and tested against fixtures, and evidence *supports* a control, which the assessor decides; the control-to-KSI pairs are the chapter's own.

If the chapter changes, the deck is rebuilt from it, and re-recorded.
