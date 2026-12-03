# Building Information Protection, Chapter 08 — Drift, Metrics and the Monthly Evidence Run: narrated tour

**Deck name: DW_IP_08_Drift_Metrics_Evidence.** A narrated tour of [Chapter 08 — Drift, Metrics and the Monthly Evidence Run](../../docs/project-plans/developer-workbooks/information-protection/08-drift-metrics-and-the-monthly-evidence-run.md) in the developer workbook *Building Information Protection*. **The chapter has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in chapter mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the chapter footnotes each slide cites (`cite`) |
| `DW_IP_08_Drift_Metrics_Evidence.pptx` | The deck, built from `build.js`: seventeen narrated slides (the title and the content slides in Why, What, Who and How order), then a backup section with the chapter's footnotes in full. Not committed; it joins an edition's Release |

**Not recorded yet.** The sources were written on December 3, 2026, while deck recording is on hold for the workbook's cleanup. There is no narration audio, caption track, script, narrated deck or video yet, and the Videos page doesn't list it. When recording resumes: `narrate.py`, `captions.py` and `link_sources.py`, then, on a workstation where PowerPoint is free, `build_narrated.ps1` and `export_mp4.ps1`, as in the kit's README; upload the MP4 to the videos Release and run `scripts/generate_video_manifest.py`, then `link_tours.py` so the chapter links its tour.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/dw-ip-08-drift-metrics-evidence/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `python presentations/_build/a11y_check.py presentations/dw-ip-08-drift-metrics-evidence/DW_IP_08_Drift_Metrics_Evidence.pptx`, `scripts/check_ksi_pairs.py` and `scripts/check_neutrality.py` passed on the December 3 build (about 10.3 minutes of narration, 1 of 1 footnotes cited).

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part for a presenter, the chapter footnotes the slide relies on, in full, and the sections it draws on. Every fact comes from the chapter and the sources it footnotes (Microsoft Learn's "Turn auditing on or off," and the drift signals, metrics and severity ladder the chapter takes from *Information Protection* and *Governance, Drift & Evidence*); the deck adds none. The narration names each source by its original and each book by its title. The Lab 1 slides show the kit's real output on its fictional fixtures (`data/kit-captures/ip/08-3.txt` to `08-8.txt`). The chapter's labels carry over: the code is illustrative and tested against fixtures, and evidence *supports* a control, which the assessor decides; the control-to-KSI pairs are the chapter's own.

If the chapter changes, the deck is rebuilt from it, and re-recorded once it has been recorded.
