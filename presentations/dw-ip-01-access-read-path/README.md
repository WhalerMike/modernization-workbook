# Building Information Protection, Chapter 01 — Access and the Read Path: narrated tour

**Deck name: DW_IP_01_Access_Read_Path.** A narrated tour of [Chapter 01 — Access and the Read Path](../../docs/project-plans/developer-workbooks/information-protection/01-access-and-the-read-path.md) in the developer workbook *Building Information Protection*: the three shells and how GCC connects to them, what the guide leaves (which tenant answered, what a role group should hold, which role each read needs), the declared reads in `config/calls.json`, the settings, the access check and its three files, who keeps the role register, two labs, the facts the code depends on, the evidence, the dangers and the checklist. 16 narrated slides (the title and 15 content slides in Why, What, Who and How order), about 10 minutes, then a backup section with the chapter's footnotes in full. **The chapter has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in chapter mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the chapter footnotes each slide cites (`cite`) |
| `DW_IP_01_Access_Read_Path.pptx` | The deck, built from `build.js`. Not committed; it joins an edition's Release |

**Not recorded yet.** The sources were written on December 3, 2026, while deck recording is on hold for the workbook's cleanup. There is no narration audio, caption track, script, narrated deck or video yet, and the Videos page doesn't list it. When recording resumes: `narrate.py`, `captions.py` and `link_sources.py`, then, on a workstation where PowerPoint is free, `build_narrated.ps1` and `export_mp4.ps1`, as in the kit's README; upload the MP4 to the videos Release, run `scripts/generate_video_manifest.py`, then `link_tours.py` so the chapter links its tour.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/dw-ip-01-access-read-path/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `a11y_check.py`, `check_ksi_pairs.py` and `check_neutrality.py` passed on the December 3 build.

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken, about 1,521 words in all), a Detail part with the chapter's full content for a presenter, the chapter footnotes the slide relies on, in full, and the chapter sections it draws on. Every fact comes from the chapter, its footnotes and its Lab 1 captures; the deck adds none. The Lab 1 slides show real kit output from `data/kit-captures/ip/`: captures `01-3` (the access check), `01-4` (the findings member by member), `01-5` (the sixteen declared reads) and `01-6` (the tests). The deck cites 3 of the chapter's 3 footnotes. The narration names each source by its original (Microsoft Learn, NIST, FedRAMP) and each book by its title. The KSIs are the chapter's own control-to-KSI pairs, and the deck says the kit's output *supports* a control, which the assessor decides. The example code is illustrative and tested against fictional fixtures, not run against a production tenant, and the deck says so.

If the chapter changes, the deck is rebuilt from it, and re-recorded once it has been recorded.
