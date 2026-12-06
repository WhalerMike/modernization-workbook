# Building Information Protection, Chapter 03 — The Data Inventory: narrated tour

**Deck name: DW_IP_03_Data_Inventory.** A narrated tour of [Chapter 03 — The Data Inventory](../../docs/project-plans/developer-workbooks/information-protection/03-the-data-inventory.md) in the developer workbook *Building Information Protection*: the guide's Validate step, what it leaves (the register as data, counts not items, GCC), the class register's four columns, the inventory check's pass, warn and fail rows, who owns the classes, two labs, the facts the code depends on, the evidence, the dangers and the checklist. 14 narrated slides (the title and 13 content slides in Why, What, Who and How order), about 8 minutes, then a backup section with the chapter's footnotes in full. **The chapter has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in chapter mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the chapter footnotes each slide cites (`cite`) |
| `DW_IP_03_Data_Inventory.pptx` | The deck, built from `build.js`. Not committed; it joins an edition's Release |
| `DW_IP_03_Data_Inventory_Narrated.pptx` | The self-running edition: narration audio and a caption track on every slide, backup section dropped. Not committed; it joins an edition's Release |
| `DW_IP_03_Data_Inventory_Narrated.mp4` | The video, about 8 minutes, on the [videos release](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/DW_IP_03_Data_Inventory_Narrated.mp4) |
| `DW_IP_03_Data_Inventory_Narrated.vtt` | The video's caption track |
| `DW_IP_03_Data_Inventory_Narration_Script.md` | The spoken narration, slide by slide (about 1,240 words) |

**Recorded December 5, 2026.** The narration audio, caption track, script, narrated deck and video are built from these sources, and the [Watch page](../../docs/presentations/watch.md) lists the video.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/dw-ip-03-data-inventory/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `a11y_check.py`, `check_ksi_pairs.py` and `check_neutrality.py` passed on the December 3 build.

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken, about 1,246 words in all), a Detail part with the chapter's full content for a presenter, the chapter footnotes the slide relies on, in full, and the chapter sections it draws on. Every fact comes from the chapter, its footnotes and its Lab 1 captures; the deck adds none. The Lab 1 slides show real kit output from `data/kit-captures/ip/`: captures `03-3` (the inventory check), `03-4` (where the content is; the first class's three rows are left out, because that type's name matches the build's neutrality list, and the slide gives those counts from `03-3` instead) and `03-5` (the test). The deck cites 3 of the chapter's 3 footnotes. The narration names each source by its original (Microsoft Learn, NIST, FedRAMP) and each book by its title. The KSIs are the chapter's own control-to-KSI pairs, and the deck says the kit's output *supports* a control, which the assessor decides. The example code is illustrative and tested against fictional fixtures, not run against a production tenant, and the deck says so.

If the chapter changes, the deck is rebuilt from it, and re-recorded.
