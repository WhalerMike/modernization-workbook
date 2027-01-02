# Contributing and Governance

This repository is a living project. Content is accepted when it meets the quality bar below and fits the existing structure.

## Quality bar

- No internal branding, product-family names, or document identifiers
- Language usable by an external program team or leadership audience
- Placed under a logical path in `docs/`
- Short note at the bottom: "Cleaned extraction for project use." or equivalent
- Diagrams use white-background style where practical; SVG preferred
- Claim language: a technology, kit or page **supports** a control or requirement; it never by itself satisfies one (see [Claim language](#claim-language-supports-not-satisfies) below)

## How to propose a change

1. Open an issue or pull request describing the change and the section it belongs to.
2. For new material, indicate whether it is a cleaned extraction or original content.
3. Update the relevant section README and the root README index if the change adds a new entry point.

### Where new work goes: one home per type

The workbook follows Microsoft Learn's content types. Every page is one type, and each type has one home:

| Type | Learn equivalent | Home | What it holds |
|---|---|---|---|
| Book chapter | Overview and concepts | `docs/books/bNN-*/` | The vendor-neutral narrative: why, what, and the design. Book 19 is the code companion: a developer workbook built on `examples/` |
| Explainer | Concept article | `docs/books/explainers/` | One concept in plain language, vendor-neutral, serving one or more books |
| Implementation guide | How-to guide | `docs/books/guides/` | How to build a book's design, as gates with steps, a **Validate** step, rollback and evidence; may name products |
| Evaluation | Technology choices | `docs/evaluations/` | A product or platform judged against a book's requirements, with the evidence for and against |
| Training | Learning path | `docs/training/` | Modules that teach a skill in order, built from existing guides, decks and labs |
| Reference | Reference | `docs/reference/` | Lookup tables: commands, crosswalks, mappings |
| Project plan / developer workbook | (none) | `docs/project-plans/` | A schedule of a guide's gates, and the code workbooks for its tracks |
| Deck and video | Shows | `presentations/` and the Presentations page | Presentations of a book or guide |

Four rules keep this from sprawling:

1. **A page doesn't change type or home.** If its type was wrong, fix it once, with an alias for the old address; don't move it back and forth.
2. **Link, don't repeat.** A guide links to the book chapter that explains a concept instead of restating it; a training module links to guide sections, decks and labs instead of rewriting them. New text says only what nothing else already says.
3. **One deck series per guide**, at the level of its gates. A book may have its own executive and technical decks; a guide does not add further tiers. A developer workbook may add a narrated story deck that follows one case through its chapters, and one narrated tour per chapter.
4. **New guides fill a real gap.** Before starting one, name the book chapters it builds on and the step-by-step work they don't already give.

### An implementation guide is finished when it has all four pieces

1. **The guide**, in gates, carrying the two layers below.
2. **One narrated deck series** at the level of its gates.
3. **A developer workbook** in `docs/project-plans/developer-workbooks/` (Book 19 for the Attribute-Driven Migration): chapters built on tested code in `examples/`, each with **Lab 1** on fixtures with no tenant, **Lab 2** in a test tenant or instance with a way to back it out, the verified facts, dangers and a checklist. It links to chapters other workbooks already teach instead of rebuilding them.
4. **A training path** in `docs/training/`: modules in order, each pointing to the guide sections, decks and workbook labs it uses, with a short knowledge check. The only new writing is the path, the module framing and the questions.

Until all four exist, the guide's "pieces" table names the missing ones as planned.

### Labs and kits

- **Exact commands.** Every lab step (workbook Lab 1 and Lab 2, training exercises) is the exact command in a fenced `powershell` or `bash` block, ready to paste and run from the folder the lab names. File edits are commands too. Values the reader supplies are `<placeholders>`, listed once at the top of the lab. Expected output follows, as a `text` block or the captured terminal image. Prose says why and what to look for, never what to type. A portal-only action is a numbered click path with the exact names.
- **Real output.** Lab 1 runs on fixtures, and every Lab 1 command is run as printed: `python scripts/kit_captures.py <key> --images --pages` records the output the pages show, and `--check` confirms it still matches the kit.
- **Deploying to test and production.** A developer workbook's last chapter is a runbook: one settings file per environment, a pre-flight, Stage 1 in a live test environment (staged enable, smoke test, rollback), a go/no-go, Stage 2 in production, and the evidence. The kit's `deploy/` scripts give dry-run modes, and the chapter says plainly that they haven't been run against a live tenant.
- **Requirements and evidence per step.** Each scripted step names the requirements it supports (NIST SP 800-53 at Moderate, OMB, CISA, FedRAMP) and the KSIs it aligns to, and the script writes the evidence an ISSO keeps: timestamped, hashed records carrying the control and KSI ids. A stage's go/no-go requires that evidence. KSIs are provider-side FedRAMP 20x indicators; the agency aligns its own evidence to them.
- **Agency inputs.** Kits take agency data through neutral templates and Copilot prompts that the agency fills inside its own environment. Fixtures are fictional (`contoso.example`), written by a script.
- **PowerShell edition.** Cloud kits (Microsoft Graph, Azure) require PowerShell 7; on-premises kits require Windows PowerShell 5.1. Each script declares its edition with `#Requires -Version`, and [Set Up for the Labs](docs/training/lab-setup.md#powershell-7) lists them.

### What every implementation guide and training module must carry

Microsoft Learn says how to do something on the current commercial service. It doesn't say what a federal agency must do and prove, or how to get there from where most agencies are. Every implementation guide, and every training module, carries both:

- **Federal requirements and evidence.** For each gate or module: the requirements it supports (an OMB memorandum, a CISA directive or binding operational directive, a NIST SP 800-53 control at Moderate, NIST SP 800-63, FedRAMP) and the evidence an ISSO keeps for them, worded as the claim-language rule below sets out. Link the [federal framework crosswalk](docs/reference/federal-framework-crosswalk.md) or the book's requirements appendix rather than restating them.
- **Where agencies are.** The starting state the guide assumes (for example, Active Directory with OU-based policy, an on-premises HR system, a government cloud tenant), a **government-cloud availability** check for each feature it relies on, citing Learn's GCC availability page with the date it was read, and an **interim path** where a feature isn't available yet or a legacy system has to stay.
- **Other providers' government clouds** ([WD-157](docs/about/decision-register.md#wd-157)). One stays only where a workload runs there or the provider's commercial side lacks the same authorization. The program's AWS estate runs in AWS GovCloud (US): pages, kits and decks name it as the program's AWS environment, and scripts default to `us-gov-west-1` with the `aws-us-gov` partition. Oracle US Government Cloud (realm OC2) stays where HR or Oracle pages need it, without stating which realm the HCM application runs in; Google Assured Workloads appears only in cross-provider comparisons; Oracle US Defense Cloud and its impact-level wording stay out.

Cite Microsoft Learn first for how a Microsoft feature works, and federal primary sources for what is required. Any comparison of cloud platforms covers AWS, Azure and Oracle Cloud Infrastructure.

### Claim language: supports, not satisfies

A technology, kit, configuration or page never by itself satisfies, meets, closes, fulfills, achieves compliance with or ensures compliance with a control or requirement: a NIST SP 800-53 control, an RMF task, an OMB memorandum, a CISA binding operational or emergency directive, a FedRAMP Key Security Indicator, TIC 3.0 or any other. The rule also covers baseline policies, such as ScubaGear MS.* policy IDs, CIS benchmark recommendations and STIG rules: a configuration addresses or supports MS.AAD.1.1v1, it doesn't meet it. Only an assessor or authorizing official determines that a control is satisfied, and the organization still owns the organization-defined parameters, the policy and procedures, and assessment and authorization.

- **Say what it does for the control.** Use *supports*, *contributes to* or *provides evidence for*, and name what is left to the organization where it matters.
- **These stay as they are:** a source quoted verbatim; what an assessor or authorizing official decides; a requirement described as a requirement ("the memo requires agencies to meet..."); a page saying something does *not* satisfy a control; and the workbook's own dates and plans that aren't compliance claims ("meets the January 12 date").

Before: *This gate meets NIST SP 800-53 AC-2 and IA-4.*
After: *This gate supports NIST SP 800-53 AC-2 and IA-4. Its output is evidence for them; your organization still sets their parameters, policy and procedures, and the assessor decides whether each is satisfied.*

`scripts/check_claims.py` flags a satisfy-family verb near a control or requirement on a published page (see [Checking a pull request](#checking-a-pull-request)). Mark a legitimate use with `<!-- claims-ok: reason -->` on the same line or alone on the line above; the reason is required. [Sources and verification](docs/about/sources-and-verification.md#claim-language) explains the rule to readers.

### Implementation guidance conventions

Every chapter or guide section that gives an implementation procedure follows the conventions in [Book 00, Appendix D](docs/books/b00-orientation/appendix-d-control-states-and-evidence.md): the five control states (Designed, Configured, Enforced, Evidenced, Operated), the How-section template (prerequisites, pilot, report-only or audit phase, enforcement, rollback, exclusions, telemetry, evidence, day-two ownership, or "not applicable" with a reason), primary sources with last-verified dates, the terminology rules, an authority label on each recommendation, the evidence checklist, change safety, and the Zero Trust assessment-mapping block. The appendix has a copy-ready Markdown block for each. New and changed How sections follow it; existing pages are brought in line when they are next revised, and a "must" is relabeled only where it is really a recommendation. Guidance never closes a control: a finding is ready for closure when every applicable state has evidence, and the authorizing official or assessor decides. `data/zta-closure/coverage.yml` tracks which instruction of the Zero Trust Assessment closure update each page carries ([coverage page](docs/reference/zta-closure-coverage.md)).

### Status labels

Until it is reviewed and proved, a page carries `research-status` (`draft`, `in review`, `proved`, `published`) and `last-reviewed` in its front matter, and a claims log at `_verification/<page>.md` beside it. The banner filter (`assets/research-banner.lua`) labels the page, and the weekly source watch checks its sources and its review date. What each status means, and what moves a page to the next, is in [Status labels for guides, explainers, evaluations and training](docs/about/sources-and-verification.md#status-labels).

**Baseline status.** At the baseline edition, `status: draft` becomes `status: baseline` on the book chapters (`docs/books/b00-*` to `b19-*`) and on the gated pages the editor has approved (`review-status: approved`, fingerprint current). Baseline means complete, checked against every other book, and approved by the workbook's editor; changes are tracked against the baseline edition's date; it does not claim independent peer review. Pages with a `research-status`, and `status: Active` or `scaffold` pages, are left alone. Don't change `status` to `baseline` by hand: `python scripts/set_baseline_status.py` (a dry run by default) lists what would change and what is held back, and `--apply` does the cut. The Books page's Status column is generated by `scripts/generate_book_metrics.py`, which writes Baseline once a book's chapters all say so.

### Consistency rules

`python scripts/check_consistency.py` reports where a published page breaks one of these. It changes nothing.

- **Status notice.** When a page is added to a baseline book, the book's status notice names it as added after the baseline and a draft until the next one, as [Book 15](docs/books/b15-day2-operations/index.md)'s does.
- **Checking dates.** A book says when its claims were *first* checked and that later additions and checks are dated in the notes, so the sentence stays true as sources are re-read.
- **Closing section.** A chapter ends with "Key takeaways": a few numbered points that restate what the chapter says and add nothing new. A chapter on who owns the work may end with "What changes, in one table" instead. Book 19 and the Book 06 runbooks keep their own templates. Chapters written before January 2027 are being brought up to this one book at a time.
- **The program has no experience.** The [program](docs/books/b00-orientation/02-how-to-use-this-workbook.md#the-program) is a model, so nothing is "the program's experience". Write what the workbook recommends, expects or judges, or cite a source.
- **Callout titles in Word.** A callout's title is bold text in the Word files, not a heading, so it stays out of the contents list. A chapter's closing section keeps its heading. `scripts/bundle-filter.lua` does this; a page needs nothing.

## Checking a pull request

A full site render takes most of an hour, so pull requests get a tiered check instead: `scripts/check_changed.py`, which the **Pull request checks** workflow (`.github/workflows/pr-checks.yml`) runs on every pull request to `main`. It compares the branch with its base and picks one of three tiers.

| Tier | When | What runs |
|---|---|---|
| **FULL** | `_quarto.yml`; anything in `assets/`, `docs/filters/`, `_extensions/` or `docs/_*`; a `_metadata.yml`; a file a published page pulls in with the `include` shortcode; `scripts/generate_*.py`, `write_redirects.py`, `redirects.yml`, `build_bundles.py`, `bundles.yml` or `bundle-filter.lua`; the deploy workflow; a page with a `listing:` (each book's `index.md`); `docs/presentations/videos.json`; a published page renamed or deleted; or more than 25 published pages affected | The deploy workflow's build without the deploy: site map, DOCX and HTML render, every Word bundle and kit zip, then the link, footnote, redirect and video-manifest checks |
| **CHANGED** | Published pages changed, directly or through an image they embed | Site map; render only those pages to HTML; check their links and `#anchors`, and links from anywhere in `docs/` to their headings; check footnotes; build only the Word bundles that contain them; validate the redirect map |
| **NONE** | Nothing the site publishes changed, for example only deck binaries, example code or unpublished notes | Only the checks below |

Whatever the tier, the changed files also select: the deck accessibility check (`presentations/_build/a11y_check.py`) for changed decks, the narration-audio check (`scripts/check_narration_audio.py`) for a deck whose narration text or recorded timings changed, so a clip recorded from older text fails, a kit zip build for a changed `examples/` kit, the kit's own test suites for a changed `examples/` kit that has a `tests/` folder (`scripts/run_example_tests.py`: Pester and pytest, on Linux; every kit's when the runner or the workflow changes; the drift pipeline's too when `non-person-identity` or `privileged-access` changes, because its tests read their evidence runs), the video manifest and project plan staleness checks, the authorities-table check (`scripts/render_authorities_table.py --check`, for the spine or a `docs/compliance/` page), the evidence-map check (`scripts/check_evidence_maps.py --check`, for a map in `examples/evidence-maps/` or its schema), the command-help check (`scripts/command_reference.py --check`, for changed example code), the Learn coverage check (`scripts/learn_coverage.py --check`, for any changed file under `docs/`, `examples/` or `data/` or a deck's build script or narration), the agency-neutrality check (`scripts/check_neutrality.py`, on every changed file, or on every file when the term list or the baseline changes), the claim-language check (`scripts/check_claims.py --check`, on every changed published page, or on every page when the baseline or the checker changes), the organization-identifier check (`scripts/check_identifiers.py`, on every changed published page), and the script's unit tests (`scripts/tests/`).

Two of those also run weekly on all of `main`, in the **Weekly gates** workflow (`.github/workflows/weekly-gates.yml`, Mondays after Source watch): the neutrality check over every file, which catches a direct push, and the evidence maps judged at today's date, so a stale link or an agreement term coming due is reported without anyone editing the map. Findings go to one open issue, "Weekly gates: findings," which is closed when a run comes back clean.

- **Agency neutrality.** The terms are stored as salted hashes in `data/neutrality-terms.txt`, so the list doesn't name them; add one with `python scripts/check_neutrality.py --add` (it reads the term from stdin). A hit reports the file and line (for a Word, PowerPoint or Excel file or a .zip, the part and the paragraph, slide or row), never the words, because logs and issues on this repository are public. The check reads the text inside `.docx`, `.pptx` and `.xlsx` files and one level into `.zip` archives, and matches file and folder names too, so an upload through the GitHub web page is covered, including in `InBox/` and `assets/`; a file over 50 MB or one it can't open is a warning, not a failure. A line that has to stay, such as an old redirect alias, goes in `data/neutrality-baseline.txt` by a reviewed change; that list only shrinks.
- **Claim language.** The check reads `.md` and `.qmd` pages the site publishes and the example kits' `README.md` files, skipping code, quoted text, blockquotes and note definitions, and flags a line where *satisfies*, *meets*, *closes*, *fulfills*, *achieves compliance* or *ensures compliance* sits in the same clause as a control or requirement (AC-2, an RMF task, M-22-09, BOD 25-01, a ScubaGear policy ID such as MS.AAD.1.1v1, a KSI, TIC, FedRAMP, or the words control or requirement). Negations ("doesn't satisfy") and requirements described as requirements ("agencies must meet") pass. Rewrite a hit by meaning, or mark a legitimate use with `<!-- claims-ok: reason -->`. Lines that predate the check are in `data/claims-baseline.txt`, which only shrinks; `python scripts/check_claims.py --report` counts hits per file and folder, and `--list` prints each line.
- **Organization identifiers.** `scripts/check_identifiers.py` reads the same published pages as the claim check and flags a `.onmicrosoft.com` tenant name that isn't a documented example tenant (Contoso, Fabrikam, `tenant`, `yourdomain`, `agency`, `example` and names starting with them), anywhere on the page, and a real-looking GUID in prose outside code. Synthetic GUIDs (Learn's `00001111-aaaa-2222-bbbb-3333cccc4444` format, runs and counting sequences) pass. It reports the file and line, never the value. Use a placeholder, or mark a legitimate use with `<!-- identifiers-ok: reason -->`.
- **Learn coverage map.** `data/learn-coverage/` lists every Microsoft Learn page on Windows Server identity, Microsoft Entra, and Windows Server releases (`get-started`), security and file server (SMB), with the workbook files that cite each one, and [the Learn Coverage Map](docs/reference/learn-coverage.md) is generated from it. A change that adds or removes a link to one of those pages has to carry the regenerated data and page: run `python scripts/learn_coverage.py --offline` (no network) and commit both. Reviewers set each page's `coverage`, `note` and `workbook` by hand in the data file and regenerate the same way; the script keeps those fields. `python scripts/learn_coverage.py` (with network) adds the pages Microsoft published since the last refresh, which the weekly source watch lists.
- **Evidence maps.** A map follows `data/schemas/evidence-map.schema.json` and the rules in [Book 18, Chapter 02](docs/books/b18-application-modernization/02-triaging-the-portfolio.md). Its `<map>.summary.md` is generated: edit the map and run `python scripts/check_evidence_maps.py`.

What the link and footnote checks look for:

- **Links**: every relative link must reach a file that exists, a page the site publishes (not an unpublished `.md`; link those on GitHub), a redirect, or a download the build makes (`downloads/<bundle>.docx`, `downloads/<kit>.zip`). Every `#anchor` must match a heading id (as Quarto generates it) or an explicit `{#id}` on the target page.
- **Footnotes**: no note referenced but undefined, or defined twice; and note names unique across each Word bundle, because the bundle joins its pages into one document. A note defined but never referenced is a warning.

In the FULL tier the link and footnote checks cover every published page, but only problems on pages the change touched, or links to them, fail the run; the rest are listed as warnings.

When the check renders pages (the CHANGED and FULL tiers), the run keeps them for 7 days as the `rendered-pages` artifact, without the Word bundles and kit zips, and its summary links the download and lists the pages. Unzip it and open a page in a browser to see the change as the site will show it, without rendering locally.

Run it locally before opening a pull request (Python 3.10+ with PyYAML, and Quarto on `PATH`):

```bash
python scripts/check_changed.py --dry-run     # the tier, the reason and the plan
python scripts/check_changed.py               # run it (against origin/main)
python scripts/check_changed.py --base origin/main --force-full
python -m unittest discover -s scripts/tests  # the tier rules' tests
python scripts/run_example_tests.py --list    # the example kits' test suites
python scripts/run_example_tests.py privileged-access   # one kit's suites (needs pwsh with Pester 5, pytest)
```

Locally the changed files include uncommitted edits to tracked files (`--committed-only` leaves them out; `--include-untracked` adds new files). `--files a.md b.svg` (or `--files @list.txt`) plans for a given file list, `--max-pages N` moves the FULL threshold, and `--skip-docx` drops the slow per-page DOCX render from a local FULL run. A CHANGED run renders the pages in the site's design (`python scripts/newlook/render.py <page>`, one call per page or folder) into `_site-newlook/` and puts back the books table that the pre-render step rewrites, so it leaves no edits behind. Run `git fetch origin main` first so the comparison is against the current `main`.

### How the site is published

The deploy workflow (`.github/workflows/quarto-pages.yml`) runs two builds in parallel. The **site** job renders every page in the site's design with `python scripts/newlook/render.py` (`_quarto.yml` with `newlook/_quarto-newlook.yml`; the home page is `docs/new-look/index.md`), then writes the exports for AI tools beside the pages (`scripts/build_ai_exports.py --site _site-newlook`: llms.txt, a `.md` copy of each page, llms-full and the knowledge pack) and the search index. The **downloads** job renders each page's Word file (`quarto render --to docx`) and builds the Word editions and chapter files (`scripts/build_bundles.py --out _downloads/downloads --chapters _downloads`) and every kit zip, at the paths the site serves them from. `scripts/newlook/assemble.py` puts the two together, forwards the addresses of the earlier `/new-look/` preview and `/classic/` copy to the same pages at the root, and fails the deploy if any address in `data/site-addresses.txt` (every file the site served when the list was last refreshed) no longer resolves, or if a forwarding page has no target; the run's summary lists what changed. Refresh that list only on purpose, after adding a redirect for each page that moves: copy `site-addresses.txt` from a deploy's `url-diff` artifact over it, or run `assemble.py` with `--write-baseline`. The previous design (`_quarto.yml` on its own, with a "classic" profile and home page `index.qmd`) is archived (WD-190): it is no longer built or published. `index.qmd` and `_quarto.yml` stay, because the site's build reads them. To see a page locally, run `python scripts/newlook/render.py docs/new-look` (or another page or folder) after `python scripts/command_reference.py` and `python scripts/generate_workbook_map.py`; the output is in `_site-newlook/`.

### How the Word files are laid out

`scripts/build_bundles.py` applies one layout to every Word file, so a page needs no Word formatting of its own.

**In every file, a single chapter included:**

- A table up to half a page stays on one page. A longer one splits only between rows, repeats its heading row on each page, and never leaves one row alone at the top or bottom. The line that introduces it ("... as four tracks:") stays with it.
- A wide table goes on a sideways page only when its words don't fit upright, or when it is long and its rows would be tall, because each sideways page leaves part of the pages around it empty (`assets/landscape.lua`).
- An image is at most 6.5 inches tall, so its caption stays with it and the page before isn't left mostly empty.
- Every page has the running header and page number.

**In a file that joins several pages (a book, a guide, a developer workbook, a reference set):**

- Each page of the site starts on a new page. A chapter or appendix with an "In this chapter" callout gets an opening page: its number, title, one-line summary, the callout, and the lead before the first section when it is short.
- Footnotes go into one Notes section at the end, grouped by chapter. The numbers restart in each chapter and each note links back to the text. In a single-chapter file, the notes end that chapter.
- The version and revision history (a level-2 heading with the id `version-history`) becomes the last appendix, and the version goes on the cover.

To build one file differently, use `python scripts/build_bundles.py --only <name>.docx` with `--notes chapter` (notes after each chapter) or `--no-toc` (no contents list). Text left alone on a page usually means a long lead before a tall figure; move the figure in the chapter rather than adding a page break.

## Help for example commands

Every command in `examples/` needs help, because the [Command Reference](docs/reference/commands.md) is built from it on every deploy:

- **A PowerShell function a module exports, or a script:** comment-based help with a `.SYNOPSIS` and at least one `.EXAMPLE`. Put a function's help just inside its body, before `param`, and a script's at the top of the file. `Get-Help <command> -Full` and `<command> -?` then show it.
- **A Python tool** (a file with `if __name__ == "__main__"`): a module docstring whose first line is the synopsis and which contains at least one line that runs the tool (`python tool.py --fixture ...`). Use argparse, so `--help` works.

`python scripts/command_reference.py --missing [--kit <kit>]` lists what's missing; the pull request checks fail while anything is. Files under a kit's `tests` folder and the pinned samples in `examples/third_party` aren't commands. Run `python scripts/command_reference.py` to build the page body locally before a render.

## Versioning

- Major structural changes (new series, renamed sections) are noted in `STATUS.md`.
- Individual documents carry a short provenance note; full history is in git.
- Published states of the workbook are kept as **editions**, below.

## Editions and the archive

The site always shows `main`. An **edition** is a fixed state of it: a git tag `edition-YYYY.MM`, named for the month it is cut (a second cut in the same month is `edition-YYYY.MM.N`), and a GitHub Release on that tag holding the edition's built files. Large binaries belong on Releases, not in git: each asset can be up to 2 GiB, a Release holds up to 1,000 assets, and Releases don't count toward the repository's size.

| What | Where |
|---|---|
| The record of every edition: date, summary, and the changes to each book, guide and developer workbook | `data/editions.yml` (hand-edited after the cut script drafts it) |
| Each edition's file list | `data/edition-assets/<edition>.json` (written by the cut script from the Release) |
| Each book's version and revision history | The "Version and revision history" section at the end of the book's `index.md` (each guide's page, each developer workbook's `index.md`), generated |
| Every edition and its files, and the other releases (kits, video sets) | The [Archive](docs/about/archive.md) page, generated |
| The files themselves | The edition's Release: `https://github.com/WhalerMike/modernization-workbook/releases/tag/<edition>` |

A book is version 1.0 in the first edition it appears in, and one step up (1.1, 1.2) in each later edition that changes it. To start a new major version, set `version: "2.0"` on the book's entry in that edition. **The baseline edition is the exception:** the edition marked `baseline: true` in `data/editions.yml` sets every book, guide and developer workbook to **Version 2.0** at once, whether or not that edition touched it, and its 2.0 row says "Release 2.0, the baseline" along with any merged changes; "every" means every one that existed at the edition's tagged commit (its `commit:`). A book, guide or developer workbook created after the baseline gets no 2.0 row: it says "not published in an edition yet" until an edition carries it, and starts at 1.0 there. One that was in the baseline and only gained pages since keeps its 2.0 row. A later edition that touches an item goes 2.1, 2.2 and so on from there, per item. The 1.x rows stay as they are. Until an edition is marked baseline, nothing changes. `scripts/generate_revisions.py` writes the history sections and the Archive from the record; never edit between the `revisions:start` / `revisions:end` or `archive:start` / `archive:end` comments. A developer workbook's pages, its implementation guide among them, all count as changes to that workbook. The review gate (`scripts/source_watch/review_gate.py`) leaves the generated history section out of a gated page's hash, as it does the narrated-tour block, so a new edition doesn't send approved pages back for review; any edit outside the markers still does. Its `--check` runs in the pull request checks whenever the record, a carrying page or the Archive changes (and in the FULL tier): it fails on a stale section, an edition id or date out of order, a book the record names that doesn't exist, or an edition with no tag.

### Consistency read for an edition

The workbook had one full read of every published page. Before each later edition, read only what changed and what leans on it:

```bash
python scripts/book_crosswalk.py --read-list edition-2026.11.4
```

Give it the last edition's tag. It lists the pages to read in full, the pages elsewhere that cite them, and the books the [book map](docs/books/index.md#how-the-books-connect) shows leaning most on each changed book. Fix what the read finds before cutting the edition. Pull requests already fail on a book or chapter reference that can't be right.

### Cutting an edition

From a clean checkout of `main`, with the GitHub CLI signed in:

```bash
git fetch origin main --tags
python scripts/cut_edition.py edition-2026.10 --summary "One or two sentences on this edition." --dry-run
python scripts/cut_edition.py edition-2026.10 --summary "One or two sentences on this edition." --asset "<folder>/*.pptx" --asset "<folder>/*.zip"
```

1. The dry run prints the drafted entry: for each book, guide and developer workbook, the subjects of the pull requests merged since the previous edition that touched its folder, its diagrams or its decks. Nothing changes.
2. The real run creates the Release, and the tag with it, on `origin/main`, not marked as the repository's latest release (the kit releases keep that label). It uploads the `--asset` files, writes the entry into `data/editions.yml` and the file list into `data/edition-assets/`, and regenerates the history sections, the Archive and the video manifest (`docs/presentations/videos.json`, whose deck links name the current edition). It never deletes or replaces a release asset.
3. Publishing the Release starts the **Edition files** workflow (`.github/workflows/edition.yml`). It builds the Word editions and kit zips from the tagged commit and attaches them. To rerun it, use **Run workflow** with the tag; it skips files already on the Release.
4. When the workflow finishes, run `python scripts/cut_edition.py --refresh-assets edition-2026.10` to record the Word editions too.
5. Edit the drafted change lines in `data/editions.yml` if they need it (one short line each), run `python scripts/generate_revisions.py`, and open a pull request with `data/editions.yml`, `data/edition-assets/`, the regenerated pages and `docs/presentations/videos.json`.

**Decks and narration audio.** The built decks and the narration MP3s are not in git; each edition's Release carries them, and `data/deck-assets.json` lists them (see [presentations/_build/README.md](presentations/_build/README.md)). Cut an edition with `--decks` after `python scripts/deck_assets.py fetch --all`, so it carries every deck: it packs them, uploads them, checks the Release holds each file byte for byte (`deck_assets.py verify`), and points every deck link at the new edition (`deck_assets.py links`). The pull request checks run `deck_assets.py links --check`, which fails on a link to a deck path in the repository or to a Release file not in that edition's recorded list.

**The baseline edition (Release 2.0).** Cut it with `--baseline`. It writes `baseline: true` and `release: "2.0"` on the edition's entry (`scripts/generate_workbook_map.py` reads `baseline`; the Archive, each item's 2.0 history row and the Workbook Map name the release), and titles the GitHub Release "Federal Modernization Workbook, Release 2.0 (baseline edition YYYY.MM)". `--release-name "Release 2.0"` sets the name explicitly. The tag keeps the `edition-YYYY.MM[.N]` pattern; never create a `v2.0` tag, because the kit releases use `vX.Y` tags. The status change is a separate pull request that merges **before** the cut, so the tagged commit already says Baseline and the published edition is never touched afterwards: the cut stops while any page would still flip.

```bash
git fetch origin main --tags
python scripts/set_baseline_status.py                      # dry run: counts, the list, what is held back
python scripts/set_baseline_status.py --apply              # in its own pull request, after the editor's approvals
python scripts/generate_book_metrics.py                    # the Books page Status column reads Baseline
# reword the prose the apply step lists, merge that pull request, then from a clean main:
python scripts/cut_edition.py edition-YYYY.MM --summary "..." --baseline --decks --dry-run
python scripts/cut_edition.py edition-YYYY.MM --summary "..." --baseline --decks
python scripts/cut_edition.py --refresh-assets edition-YYYY.MM   # after the Edition files workflow finishes
python scripts/generate_revisions.py                        # every item to Version 2.0
```

An edition is never changed after it is published. A correction goes in the next edition, or a reissue in the same month (`edition-2026.10.1`). Deleting a Release or an asset needs the maintainer's explicit approval.

The repository's history still holds every deck and narration file committed before they moved to Releases. Rewriting history to drop them is written up, as an option only, in [`docs/project-management/history-rewrite-option.md`](docs/project-management/history-rewrite-option.md).

## Deferred material

Full catalogs and individual compliance books remain in source materials. Extract only when a specific pattern is needed for the workbook.

---

*For project use.*
