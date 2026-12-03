# Building Information Protection, Chapter 05 — Rights Management and Message Encryption: narrated tour

**Deck name: DW_IP_05_Rights_Management_Encryption.** A narrated tour of [Chapter 05 — Rights Management and Message Encryption](../../docs/project-plans/developer-workbooks/information-protection/05-rights-management-and-message-encryption.md) in the developer workbook *Building Information Protection*. **The chapter has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in chapter mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the chapter footnotes each slide cites (`cite`) |
| `DW_IP_05_Rights_Management_Encryption.pptx` | The deck, built from `build.js`: thirteen narrated slides (the title and the content slides in Why, What, Who and How order), then a backup section with the chapter's footnotes in full. Not committed; it joins an edition's Release |

**Not recorded yet.** The sources were written on December 3, 2026, while deck recording is on hold for the workbook's cleanup. There is no narration audio, caption track, script, narrated deck or video yet, and the Videos page doesn't list it. When recording resumes: `narrate.py`, `captions.py` and `link_sources.py`, then, on a workstation where PowerPoint is free, `build_narrated.ps1` and `export_mp4.ps1`, as in the kit's README; upload the MP4 to the videos Release and run `scripts/generate_video_manifest.py`, then `link_tours.py` so the chapter links its tour.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/dw-ip-05-rights-management-encryption/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `python presentations/_build/a11y_check.py presentations/dw-ip-05-rights-management-encryption/DW_IP_05_Rights_Management_Encryption.pptx`, `scripts/check_ksi_pairs.py` and `scripts/check_neutrality.py` passed on the December 3 build (about 8.7 minutes of narration, 5 of 5 footnotes cited). `qa_export.ps1` hasn't been run; it needs PowerPoint.

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part with the chapter's full content for a presenter, the chapter footnotes the slide relies on, in full, and the chapter sections it draws on. Every fact comes from the chapter and the Microsoft Learn pages it footnotes; the deck adds none. The narration names each source by its original and each book by its title. The Lab 1 slides show the kit's real output on its fictional fixtures, from `data/kit-captures/ip/`: 05-3 (the protection check), 05-4 (the mail flow rule table) and 05-5 (the chapter's tests). The KSIs are the chapter's requirements row, as given. The chapter's labels carry over: illustrative code tested against fixtures, *not yet specified* where Learn is silent, and evidence that *supports* a control, which the assessor decides.

If the chapter changes, the deck is rebuilt from it, and re-recorded once it has been recorded.
