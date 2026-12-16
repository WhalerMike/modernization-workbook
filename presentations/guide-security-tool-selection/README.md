# Companion guide — Security Tool Selection: An Implementation Guide

**Deck name: Guide_Security_Tool_Selection.** The narrated deck for the companion guide [Security Tool Selection: An Implementation Guide](../../docs/books/guides/security-tool-selection-implementation.md), at the level of its eight gates. **The pages it teaches are drafts, waiting for the editor's review**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by `devwb.js` in page mode.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the footnotes each slide cites (`cite`) |
| `Guide_Security_Tool_Selection.pptx` | The deck, built from `build.js`: fifteen narrated slides in Why, What, Who and How order, then a backup section with the sources in full. Not committed; it joins an edition's Release once recorded |

**Not recorded yet.** The narration is about 1,570 words, roughly ten minutes. It has no audio, captions or video, so it isn't on the Watch page.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/guide-security-tool-selection/build.js`, with the Eastern time taken from PowerShell. On December 15, 2026 the build, `qa_export.ps1` (layout, through PowerPoint) and `a11y_check.py` reported no problems.

## Notes and sourcing

Every fact comes from the guide and the sources it footnotes (Microsoft Learn, FedRAMP and the MEGABYTE Act, read December 15, 2026). Product names are examples. The deck adds no facts, and it recommends no product. If a page changes, rebuild the deck from it.
