# Building Security Tool Selection — the story deck: One Endpoint Decision, Every Check

**Deck name: STS_Story_One_Endpoint_Decision.** The story deck for the developer workbook [*Building Security Tool Selection*](../../docs/project-plans/developer-workbooks/security-tool-selection/index.md): one fictional endpoint decision, followed through all nine chapters. **The pages it teaches are drafts, waiting for the editor's review**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by `devwb.js` in page mode.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the footnotes each slide cites (`cite`) |
| `STS_Story_One_Endpoint_Decision.pptx` | The deck, built from `build.js`: fourteen narrated slides in Why, What, Who and How order, then a backup section with the sources in full. Not committed; it joins an edition's Release once recorded |

**Not recorded yet.** The narration is about 1,380 words, roughly nine minutes. It has no audio, captions or video, so it isn't on the Watch page.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/sts-story-one-endpoint-decision/build.js`, with the Eastern time taken from PowerShell. On December 15, 2026 the build, `qa_export.ps1` (layout, through PowerPoint) and `a11y_check.py` reported no problems.

## Notes and sourcing

The case is the one in the kit's fixtures ([`examples/security-tool-selection/tests/fixtures`](../../examples/security-tool-selection/tests/fixtures)). The terminal slides show what the kit really printed (`data/kit-captures/sts/`). The data is fictional, including the results for Microsoft Defender for Endpoint, so the outcome says nothing about a real product. The deck adds no facts, and it recommends no product. If a page changes, rebuild the deck from it.
