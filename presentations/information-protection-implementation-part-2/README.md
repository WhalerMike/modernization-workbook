# Implementation guide — Information Protection with Microsoft Purview, Part 2

**Deck name: Information_Protection_Implementation_Part_2.** Part 2 of the two-part narrated deck series for [Information Protection with Microsoft Purview: An Implementation Guide](../../docs/books/guides/information-protection-implementation.md). Gates G7 to G12: SharePoint and OneDrive, DLP and endpoint DLP, auto-labeling and sensitive information types, audit, insider risk and communication compliance, AI data security, and operations and evidence; then the synthetic events, requirements, dangers and what couldn't be verified. Twelve narrated slides, about 9.5 minutes. The other half is [Part 1](../information-protection-implementation-part-1/). **The guide has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in page mode (workbook key `ip`). This folder sits outside `docs/`, so the site doesn't render it.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the footnotes each slide cites (`cite`) |
| `Information_Protection_Implementation_Part_2.pptx` | The deck, built from `build.js`, then a backup section with the guide's footnotes in full. Not committed; it joins an edition's Release |
| `Information_Protection_Implementation_Part_2_Narrated.pptx` | The self-running edition: narration audio and a caption track on every slide, backup section dropped. Not committed; it joins an edition's Release |
| `Information_Protection_Implementation_Part_2_Narrated.mp4` | The video, about 9 minutes, on the [videos release](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/Information_Protection_Implementation_Part_2_Narrated.mp4) |
| `Information_Protection_Implementation_Part_2_Narrated.vtt` | The video's caption track |
| `Information_Protection_Implementation_Part_2_Narration_Script.md` | The spoken narration, slide by slide (about 1,430 words) |

**Recorded December 5, 2026.** The narration audio, caption track, script, narrated deck and video are built from these sources, and the [Watch page](../../docs/presentations/watch.md) lists the video.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/information-protection-implementation-part-2/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `a11y_check.py` and `qa_export.ps1` passed on the December 3 build.

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part for a presenter, the footnotes the slide relies on, in full, and the sections it draws on. Every fact comes from the guide and the Microsoft Learn pages it footnotes (read November 11 and 24, 2026); the deck adds none. The narration names each source by its original and each book by its title. Nothing in the guide was run in a tenant, and the deck says so. The KSIs in the notes are the guide's requirements table's, which follow Governance, Drift & Evidence, Appendix A's pairings. The guide's labels carry over: risk-based recommended, *not yet specified* for GCC where Learn is silent, and evidence that *supports* a control, which the assessor decides. The two parts together cite 21 of the guide's 22 footnotes; the note for `Connect-AipService` lists environment values for clouds outside the workbook's scope, so the decks don't carry it.

If the guide changes, the decks are rebuilt from it, and re-recorded.
