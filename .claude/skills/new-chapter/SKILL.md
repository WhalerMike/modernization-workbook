---
name: new-chapter
description: Build or finish the full implementation loop for one workbook topic in FMW — implementation guide, developer workbook with kit and labs, training path, and deck sources — as phased pull requests. Use when asked to add a guide, workbook, kit, training path or "the next chapter" for a topic, or to fill a topic's gaps.
argument-hint: <topic-id or book> [guide|workbook|training|decks|status]
---

# New chapter: the implementation loop

Builds one topic's missing pieces, one phase per pull request. The rules live in
[CONTRIBUTING.md](../../../CONTRIBUTING.md) and [AGENTS.md](../../../AGENTS.md); this
skill is the order of work and the files to touch. Don't restate those rules in pages;
link them.

Arguments: `$ARGUMENTS` — a topic id from `data/topics.yml` (or a book such as `b20`),
then optionally the one phase to do. With no phase, run **status** and propose the next one.

## 0. Status and search (always first)

1. `git fetch origin`. Status only reads: read files from `origin/main` with
   `git show origin/main:<path>` and `git ls-tree -r --name-only origin/main <dir>`, and make
   no worktree. A writing phase starts in a new worktree from `origin/main`, never the shared
   checkout: `git worktree add ../mw-<topic>-<phase> -b claude/<topic>-<phase> origin/main`
   (in Git Bash, set `MSYS_NO_PATHCONV=1` so `origin/main:<path>` isn't rewritten).
2. Read the topic's entry in `data/topics.yml`: its `workbook`, `kit`, sections and
   `gaps` (each gap reads "Needed: …" or "Not needed, because …"). **The gaps decide the
   pieces:** a piece marked "Not needed, because …" is reported as not needed with that reason,
   never proposed; a "Needed: …" gap is built as its text says, even where that differs from the
   default shape below (for example, labs that live in the learning path because there is no
   workbook). Close a gap when its phase lands, then run `python scripts/build_topics.py`.
   **A missing gap doesn't mean a piece is present.** The gaps only record what someone noted,
   and the topics table counts any video (a book's presentation counts as one). Check each piece
   on disk, whatever the gaps say. For decks, list `presentations/` on `origin/main` and look for:
   - the guide's deck series: `guide-<slug>/` or `<guide-slug>-part-<n>/` (a 12-gate guide
     usually needs two or three parts);
   - for a workbook (key `<wb>`): the story deck `<wb>-story-*/` and one tour per chapter,
     `dw-<wb>-<NN>-*/`;
   - for a learning path: one deck per module, `training-<wb>-module-<n>/`.

   A deck is *sources only* when its folder has `build.js` but no `*_Narrated.vtt` (not
   recorded yet), and *recorded* when it has both. The path's "Watch first" in
   `data/training-paths.yml` shows which video stands in for a missing one.
3. Check that the pages agree with each other. Compare each page's `review-status` with what
   the guide's pieces table (`## The pieces` or "Code, labs and training") and the path's index
   say about it. A table that still says *Draft* or *Planned* for a page that is approved or
   built is stale: report it, and fix it in the next phase's pull request. That edit sends the
   guide back to the review gate, so say so.
4. Search `origin/main` for what already covers the topic, by topic and key terms: book
   chapters, `docs/books/guides/`, `docs/project-plans/developer-workbooks/`,
   `docs/training/`, `examples/`, deck sources (`presentations/*/build.js`, `slides.js`,
   `narration.json`). Report what the search found, even when it found nothing.
   - Existing copy → extend or link it, and name it in the plan.
   - Conflicting fact, number, name or recommendation → stop and ask the editor, with links
     to each copy, before writing either version.
5. Report a table of the pieces (guide, workbook + kit, training path, labs, decks), each
   present / partial / missing / not needed, with its path or the gap's reason. Give decks one
   row per kind (guide series, story, tours, module decks) with its count, and say which are
   sources only. List any stale page from step 3, and propose the next phase. Wait for a yes
   before writing.

## 1. Guide (`guide`)

Model: `docs/books/guides/information-protection-implementation.md`.

- `docs/books/guides/<topic>-implementation.md`: one gate per book chapter it builds on. Each
  gate: what "done" means; the book procedure (linked, not repeated); a **Validate** step with
  read-only commands from Microsoft Learn and the passing result; requirements and KSIs it
  supports; evidence the ISSO keeps. A "pieces" table names any piece still missing as planned.
- Carry both layers in CONTRIBUTING "What every implementation guide and training module must
  carry": federal requirements and evidence, and where agencies are (government-cloud
  availability from Learn's GCC page with the date read, interim path for each gap).
- How sections follow Book 00 Appendix D. Claim language: *supports*, never *satisfies*.
- Verification log: `docs/books/guides/_verification/<same name>.md`.
- `review-status: pending` on the page. Never approve it yourself.
- Register: `_quarto.yml` sidebar (both places), a Word bundle in `scripts/bundles.yml`,
  the Books page guide table, `docs/downloads.md`, the topic in `data/topics.yml`; then
  regenerate with `python scripts/build_topics.py` and `python scripts/newlook/build_context.py`.

## 2. Developer workbook and kit (`workbook`)

Models: `docs/project-plans/developer-workbooks/information-protection/` and
`examples/information-protection/`.

- **Kit** in `examples/<kit>/`: read-only first; config declaring each call with its cmdlet,
  shell, role and Learn page; checks against the agency's plan; drift between two exports;
  hashed, chained evidence records carrying control and KSI ids with a `-Stage` go/no-go;
  `deploy/` preflight and scheduled run with dry-run modes; templates and Copilot prompts for
  agency inputs; fictional fixtures (`contoso.example`) from a script; Pester/pytest tests
  tagged by chapter. PowerShell 7 for Graph/Azure/cloud kits, Windows PowerShell 5.1 for
  on-premises modules; declare it with `#Requires`.
- **Workbook**: index plus one chapter per kit area, each with Lab 1 on fixtures (no tenant),
  Lab 2 in a test tenant with a back-out, verified facts, requirements and KSIs, dangers,
  a checklist; the last chapter is "Deploying to test and production". Verification log.
- **Labs are exact commands**: every step a fenced `powershell` or `bash` block run from the
  folder the lab names; `<placeholders>` listed once at the top; expected output after each;
  no commands in prose.
- **Lab 1 has two forms.** Use the first that fits the kit:
  - *Fixtures* (the default): the kit runs on fictional fixture files with no tenant or server.
    Run every Lab 1 command as printed: `python scripts/kit_captures.py <key> --images --pages`,
    then `--check`.
  - *Lab host*: when the kit checks a server or service that fixtures can't stand in for, Lab 1
    builds a temporary lab host with the kit's own builder script and runs the check against
    it. The same steps run in a GitHub Actions workflow on a fresh hosted runner, and the
    output the lab shows comes from that run's artifact, as `.github/workflows/platform-host-lab.yml`
    and `examples/platform-host/lab/` do. The lab says what the runner can't cover (no domain,
    no tenant) and leaves those steps to Lab 2.
- Register: `scripts/generate_labs.py` `WORKBOOKS`, `scripts/kit_captures.py`,
  `scripts/check_changed.py`, `scripts/build_start_kit_zip.py` `KITS` and `BUNDLES`, the kit
  loops in `.github/workflows/quarto-pages.yml` and `edition.yml`, sidebar, Word bundle,
  Downloads, `workbook:` and `kit:` on the topic. Regenerate labs and topics.

## 3. Training path (`training`)

Models: `docs/training/information-protection/`, `docs/training/defender-xdr/`.

- Index (with **Get the code**: zip, unzip and unblock commands, a first command and its
  output) and modules in order. Each module: objectives; units that point to guide gates,
  book chapters and workbook sections instead of repeating them; Lab 1 linking the workbook's
  Lab 1; Lab 2 read-only in a test tenant using the guide's Validate commands; a
  four-question knowledge check, each answer linked to where it is taught; requirements and
  KSIs. The only new writing is the path, the framing and the questions.
- **No workbook** (the topic's `workbook` gap says "Not needed"): the path's modules are the
  labs. Each module holds its own Lab 1 and Lab 2, written in full to the workbook lab rules
  above (exact commands, expected output, a fixture or lab-host Lab 1), and built on the guide's
  steps and the kit. Model: the Platform Host gaps in `data/topics.yml`.
- Register: Training page, sidebar, `generate_labs.py` (regenerate), Word bundle, Downloads,
  the guide's pieces table.

## 4. Decks (`decks`)

- One narrated deck series at the guide's gate level; for the workbook, one story deck that
  follows one case through its chapters plus one tour per chapter. Copy the structure of an
  existing set (`presentations/*-story-*`, the topic's book decks).
- Narration names the original source (Microsoft Learn, NIST, OMB, CISA, FedRAMP), never
  "Book NN"; a book is named by its title. Slide sources link through the Source Register.
- Run `python presentations/_build/a11y_check.py <deck.pptx> ...` on each changed deck.
- **Build sources only.** Don't record, export or upload video unless the editor has said
  recordings are open; list decks waiting for recording instead.

## 5. Every pull request

1. Neutral and public: no agency names, internal identifiers or real tenant values; GCC
   Moderate with commercial Azure only; AWS as GovCloud; any cloud comparison covers AWS,
   Azure and Oracle Cloud Infrastructure.
2. Checks: `python scripts/check_changed.py --dry-run`, then `python scripts/check_changed.py`;
   plus `python -m unittest discover -s scripts/tests` and the kit's tests
   (`python scripts/run_example_tests.py <kit>`).
3. One phase per pull request; stack later phases on earlier ones and say so in the body.
   The body lists what's new, where it is registered, checks run, GCC gaps found, and the
   gated pages awaiting the editor's review.
4. Open the pull request, then `gh pr merge <N> --auto --squash`.
