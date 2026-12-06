# Companion guide — The Platform Host: An Implementation Guide

**Deck name: Guide_Platform_Host.** The narrated deck for the companion guide [The Platform Host: An Implementation Guide](../../docs/books/guides/platform-host-implementation.md). **The guide has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in page mode (workbook key `ph`; the platform host has no developer workbook). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the footnotes each slide cites (`cite`) |
| `Guide_Platform_Host.pptx` | The deck, built from `build.js`: thirteen narrated slides in Why, What, Who and How order, then a backup section with the guide's footnotes in full. Not committed; it joins an edition's Release |
| `Guide_Platform_Host_Narrated.pptx` | The self-running edition: narration audio and a caption track on every slide, backup section dropped. Not committed; it joins an edition's Release |
| `Guide_Platform_Host_Narrated.mp4` | The video, about 10 minutes, on the [videos release](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Guide_Platform_Host_Narrated.mp4) |
| `Guide_Platform_Host_Narrated.vtt` | The video's caption track |
| `Guide_Platform_Host_Narration_Script.md` | The spoken narration, slide by slide (about 1,600 words) |

**Recorded December 5, 2026.** The narration audio, caption track, script, narrated deck and video are built from these sources, and the [Watch page](../../docs/presentations/watch.md) lists the video.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/guide-platform-host/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `python presentations/_build/a11y_check.py presentations/guide-platform-host/Guide_Platform_Host.pptx` and `qa_export.ps1` passed on the December 3 build (about 10.6 minutes of narration, 35 of 35 footnotes cited).

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part for a presenter, the footnotes the slide relies on, in full, and the sections it draws on. Every fact comes from the guide and the sources it footnotes (Microsoft Learn, Gitea's documentation and source at the pinned release, IIS.net, Git for Windows and WinSW, read November 26 and 28, 2026); the deck adds none. The narration names each source by its original and each book by its title. The lab facts are the `Platform host lab` workflow's run on Windows Server 2025 on November 26, 2026, as the guide quotes it; steps the lab couldn't run are marked so. The guide's labels carry over: design guidance, *not yet specified*, and evidence that *supports* a control, which the assessor decides.

If the guide changes, the deck is rebuilt from it, and re-recorded.
