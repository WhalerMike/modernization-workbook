# Building Information Protection — the story deck: One Tax Label, Every Check

**Deck name: IP_Story_One_Tax_Label.** The story deck for the developer workbook [*Building Information Protection*](../../docs/project-plans/developer-workbooks/information-protection/index.md): one fictional label followed through all nine chapters, with a "Try it" slide per chapter and eight one-question checks. **The workbook has been reviewed and approved**, and the title slide says so. It is built with the shared kit in [`../_build/`](../_build/README.md): the slides and notes are data in `build.js`, laid out by [`../_build/devwb.js`](../_build/devwb.js) in page mode (workbook key `ip`, the nine chapters' footnotes merged). This folder sits outside `docs/`, so the site doesn't render it.

## The case

The specified-CUI tax class `CUI-SP-TAX` and its label `CUI//SP-TAX` in the fictional `contoso.example` tenant, all from the kit's fixtures in [`examples/information-protection/tests/fixtures`](../../examples/information-protection/tests/fixtures):

- `inputs/class-register.csv`: the class, its owner (the CUI program manager), its label and its two types, one of which the tenant's catalog doesn't have (Chapter 03).
- `inputs/protection-plan.json`: the label encrypted for the `fti-holders` group and published by `B20-Labels-CUI-SP`; the endpoint DLP and Copilot exclusion policies for the specified class (Chapters 04 and 06).
- `snapshots/2026-11-24`: `j.doe@contoso.example` added to the label's rights and the super user feature on (Chapters 04 and 05); `snapshots/2026-10-24`: the approved baseline the drift run compares with (Chapter 08).

Scenes 1 and 2 (who reads, the export), 7 (the synthetic label events) and 9 (deployment) aren't about the label in the fixtures; the deck reads them for what they mean to it. Tying the fixture items into one case is the deck's own framing, and the slides say so as design guidance.

| File | Use |
|---|---|
| `build.js` | The slides, the spoken narration (`say`), the presenter detail (`detail`) and the footnotes each slide cites (`cite`) |
| `IP_Story_One_Tax_Label.pptx` | The deck, built from `build.js`: thirty narrated slides in Why, What, Who and How order, then a backup section with the nine chapters' footnotes in full. Not committed; it joins an edition's Release |
| `IP_Story_One_Tax_Label_Narrated.pptx` | The self-running edition: narration audio and a caption track on every slide, backup section dropped. Not committed; it joins an edition's Release |
| `IP_Story_One_Tax_Label_Narrated.mp4` | The video, about 19 minutes, on the [videos release](https://github.com/WhalerMike/modernization-workbook/releases/download/videos-2026-10-23/IP_Story_One_Tax_Label_Narrated.mp4) |
| `IP_Story_One_Tax_Label_Narrated.vtt` | The video's caption track |
| `IP_Story_One_Tax_Label_Narration_Script.md` | The spoken narration, slide by slide (about 2,940 words) |

**Recorded December 5, 2026.** The narration audio, caption track, script, narrated deck and video are built from these sources, and the [Watch page](../../docs/presentations/watch.md) lists the video.

Build (Git Bash): `source /c/tmp/deckenv.sh`, then `DATECODE="YYYY-MM-DD HH:MM ET" node presentations/ip-story-one-tax-label/build.js`, with the Eastern time taken from PowerShell. The build checks the layout, titles, narration length, sources lines, neutrality and scope, and runs the accessibility pass; `python presentations/_build/a11y_check.py presentations/ip-story-one-tax-label/IP_Story_One_Tax_Label.pptx`, `scripts/check_ksi_pairs.py` and `scripts/check_neutrality.py` passed on the December 3 build (about 19.6 minutes of narration, 37 of 37 footnotes cited).

## Notes and sourcing

Each slide's speaker notes have four parts: the narration (the only part spoken), a Detail part for a presenter, the footnotes the slide relies on, in full, and the sections it draws on. Every fact comes from the nine chapters and the sources they footnote (Microsoft Learn, read November 11 and 24, 2026); the deck adds none. The narration names each source by its original and each book by its title. The "Try it" slides show what the kit really printed on its fictional fixtures (`data/kit-captures/ip/`); Chapter 09's lab runs stand-ins, so its scene shows the settings template and the runbook's tests, as the chapter does. The pages' labels carry over: design guidance, *not yet specified* for GCC where Learn is silent, illustrative code, and evidence that *supports* a control, which the assessor decides.

If a chapter changes, the deck is rebuilt from it, and re-recorded.
