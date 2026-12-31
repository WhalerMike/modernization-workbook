# AGENTS.md

Instructions for AI coding agents that read or change this repository.

## What this repository is

The Federal Modernization Workbook: Markdown pages in `docs/` (books, guides, training, reference), structured data in `data/`, example kits and their tests in `examples/`, deck sources in `presentations/`, and the build and check scripts in `scripts/`. Quarto renders the site from `_quarto.yml` and `newlook/_quarto-newlook.yml`; see [How the site is published](CONTRIBUTING.md#how-the-site-is-published).

**Read [AI-GUIDE.md](AI-GUIDE.md) first** for how to reason with the content: authority, desired state, observed state, drift, evidence, and who decides.

## Rules for changing it

[CONTRIBUTING.md](CONTRIBUTING.md) is the full set. The ones an agent most often breaks:

- **Agency-neutral.** Never name a specific agency as the subject, and no internal branding, product-family names or document identifiers ([Quality bar](CONTRIBUTING.md#quality-bar); [Agency-neutral books](docs/about/sources-and-verification.md#agency-neutral-books)). `scripts/check_neutrality.py` checks a hashed term list.
- **GCC Moderate only.** The workbook covers Microsoft 365 GCC Moderate with commercial Azure: no GCC High, DoD or Azure Government ([WD-155](docs/about/decision-register.md#wd-155)). For other providers' government clouds, see [WD-157](docs/about/decision-register.md#wd-157).
- **Supports, not satisfies.** A mechanism, kit or page supports a control or requirement; it never satisfies, meets or closes one. Only an assessor or authorizing official decides that ([Claim language](CONTRIBUTING.md#claim-language-supports-not-satisfies); `scripts/check_claims.py`).
- **Decisions are recommendations.** The workbook's decisions are its recommendations for agencies, with reasons and options; the agency decides ([Decision Register](docs/about/decision-register.md)).
- **Microsoft Learn first.** Cite Microsoft Learn for how a Microsoft feature works, and federal primary sources for what is required ([CONTRIBUTING.md](CONTRIBUTING.md#what-every-implementation-guide-and-training-module-must-carry)).
- **Link, don't repeat.** Before adding a page, table or fact, search for content that already covers or contradicts it, and extend or link that copy ([Where new work goes](CONTRIBUTING.md#where-new-work-goes-one-home-per-type)).
- **New pages are drafts.** A new or changed gated page waits for the editor's approval; don't mark one approved ([Status labels](CONTRIBUTING.md#status-labels); `scripts/source_watch/review_gate.py`).
- **Never cut content.** Don't delete existing content to shorten or tidy a page. Repeated material moves to its one home and the other copies link to it; a wrong fact is corrected, not quietly dropped. Removing anything else needs the editor's approval.
- **Fill gaps by need.** Completeness is the goal, not symmetry. A gap a topic doesn't need is recorded as "Not needed, because …" in `data/topics.yml` rather than filled; prefer a generated addition (a Word bundle, a regenerated index) to a new page.
- **Labs are exact commands.** Every lab step is a copy-paste command in a fenced `powershell` or `bash` block, run from the folder the lab names; values the reader supplies are `<placeholders>` listed once at the top; expected output follows each step. No command in prose ([Lab conventions](CONTRIBUTING.md#labs-and-kits)).
- **Kits evidence what they do.** Each scripted kit step names the requirements and KSIs it supports, and the script writes the evidence; agency inputs are neutral templates with Copilot prompts, and fixtures are fictional ([Labs and kits](CONTRIBUTING.md#labs-and-kits)).
- **PowerShell edition.** Microsoft Graph, Azure and other cloud kits require PowerShell 7; on-premises kits (ActiveDirectory, GroupPolicy, DnsServer modules) require Windows PowerShell 5.1. Each script declares it with `#Requires -Version`, and captures run in that edition ([Set Up for the Labs](docs/training/lab-setup.md#powershell-7)).
- **Narration names the original source.** Spoken narration attributes a fact to its original source (a Microsoft Learn page, a NIST control, an OMB memorandum, CISA, FedRAMP), not to "Book NN"; when a book must be mentioned, say its title ([Rules for every deck](presentations/_build/README.md#rules-for-every-deck)).
- **Icons come from the library.** Never draw, retype or approximate an icon: find it and insert it as [assets/icons/README.md](assets/icons/README.md) says, and use a plain labeled box when there is none (`python assets/icons/icon.py check`).
- **Research stays separate.** The workbook never links to, imports or builds from the separate FMW Research repository.

## Before a pull request

Work in a new branch, or a git worktree, cut from the current `origin/main`, not in a shared checkout. After opening the pull request, turn on squash auto-merge (`gh pr merge <N> --auto --squash`); it merges once the required check passes.

Run `python scripts/check_changed.py --dry-run`, then `python scripts/check_changed.py`: it picks the checks the pull request workflow runs ([Checking a pull request](CONTRIBUTING.md#checking-a-pull-request)). The main ones:

```bash
python scripts/check_neutrality.py <files>
python scripts/check_claims.py --check <pages>
python scripts/check_identifiers.py <pages>
python scripts/check_facts.py --check
python scripts/build_catalog.py --check
python scripts/newlook/build_context.py --check
python scripts/check_ai_corpus.py
python -m unittest discover -s scripts/tests
```
