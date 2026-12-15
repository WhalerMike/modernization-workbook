#!/usr/bin/env python3
"""Cut an edition of the workbook: tag it, publish its Release, record it.

An edition is a git tag `edition-YYYY.MM` (a second cut in the same month is
`edition-YYYY.MM.N`) on a commit of main, and a GitHub Release on that tag
holding the edition's built files. This script:

  1. drafts the edition's entry for data/editions.yml: for each book, guide
     and developer workbook, the subjects of the pull requests merged to main
     since the previous edition that touched it (its folder, its diagrams, its
     decks); the first edition gets one line per unit instead;
  2. creates the Release (and with it the tag) on origin/main, not marked as
     the repository's latest release, so the kit releases keep that label;
  3. uploads the files named with --asset (globs are fine) and, with --decks,
     every deck (scripts/deck_assets.py pack); the narration-audio zips go to
     a companion Release, `<edition>-audio`, because a Release holds at most
     1,000 files. Then it checks the two Releases hold them byte for byte and
     points every deck link at the new edition (deck_assets.py verify and links);
  4. writes the entry into data/editions.yml, the Release's file list into
     data/edition-assets/<id>.json, and regenerates the revision histories
     and the Archive page (scripts/generate_revisions.py) and the video
     manifest (scripts/generate_video_manifest.py), whose deck links name
     the current edition.

Publishing the Release starts the "Edition files" workflow
(.github/workflows/edition.yml), which builds the Word editions and kit zips
from the tagged commit and attaches them. When it finishes, run
--refresh-assets to record them, then commit data/ and the regenerated pages
on a branch and open a pull request.

    python scripts/cut_edition.py edition-2026.10 --summary "..." --dry-run
    python scripts/cut_edition.py edition-2026.10 --summary "..." --decks
    python scripts/cut_edition.py --refresh-assets edition-2026.10

The baseline edition is cut with --baseline. Merge the status change first (python
scripts/set_baseline_status.py --apply, in its own pull request, so the tagged commit already
says Baseline); the cut stops while any page would still flip. --baseline writes `baseline: true`
and `release: "2.0"` on the edition's entry, and titles the Release "Federal Modernization
Workbook, Release 2.0 (baseline edition <edition>)". The tag stays edition-YYYY.MM[.N]; never a
vX.Y tag, which the kit releases use. generate_revisions.py then sets every book, guide and
developer workbook to Version 2.0.

    python scripts/cut_edition.py edition-2026.11 --summary "..." --baseline --decks --dry-run

Needs git, the GitHub CLI (`gh`, signed in with rights to publish releases),
Python 3.10+ and PyYAML. Never deletes or replaces a release asset. Uploads go in
small batches, and a batch that fails is tried again (up to four passes), skipping
the names already on the Release, so a dropped connection doesn't stop the cut.
"""

from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import deck_assets as da  # noqa: E402
import generate_revisions as gr  # noqa: E402
import set_baseline_status as sbs  # noqa: E402

ROOT = gr.ROOT
REPO = gr.REPO
UPLOAD_BATCH = 10       # files per `gh release upload` call
UPLOAD_PASSES = 4       # tries for the files a pass couldn't upload
MARKER = "# (scripts/cut_edition.py adds each new edition at the end of the list above.)"


def run(*cmd: str, capture: bool = True) -> str:
    out = subprocess.run(list(cmd), cwd=ROOT, check=True, text=True, encoding="utf-8",
                         capture_output=capture)
    return (out.stdout or "").strip() if capture else ""


def git(*args: str) -> str:
    return run("git", *args)


def quote(text: str) -> str:
    """A YAML double-quoted scalar (JSON strings are valid YAML)."""
    return json.dumps(text, ensure_ascii=False)


def draft_units(previous: str | None, commit: str, units: dict[str, gr.Unit]) -> dict[str, list[str]]:
    span = f"{previous}..{commit}" if previous else commit
    drafted = {}
    for uid, unit in units.items():
        subjects = git("log", "--first-parent", "--format=%s", span, "--", *unit.paths).splitlines()
        subjects = list(dict.fromkeys(s.strip() for s in subjects if s.strip()))
        if not subjects:
            continue
        if previous is None:
            drafted[uid] = [f"First edition ({len(subjects)} merged changes since the {unit.kind} began)"]
        else:
            drafted[uid] = list(reversed(subjects))        # oldest first
    return drafted


RELEASE_NAME = re.compile(r"Release (\d+\.\d+)")


def release_title(eid: str, release_name: str | None = None) -> str:
    """The GitHub Release's title; the baseline edition's carries its release name."""
    if release_name:
        return f"Federal Modernization Workbook, {release_name} (baseline edition {gr.edition_label(eid)})"
    return f"Federal Modernization Workbook, edition {gr.edition_label(eid)}"


def entry_text(eid: str, date: dt.date, commit: str, summary: str, drafted: dict[str, list[str]],
               release_name: str | None = None) -> str:
    lines = [f"  - id: {eid}", f"    date: {date.isoformat()}", f"    commit: {commit}",
             f"    summary: {quote(summary)}"]
    if release_name:
        lines += ["    baseline: true", f"    release: {quote(RELEASE_NAME.fullmatch(release_name).group(1))}"]
    if drafted:
        lines.append("    units:")
        for uid, changes in drafted.items():
            lines += [f"      {uid}:", "        changes:"] + [f"          - {quote(c)}" for c in changes]
    return "\n".join(lines) + "\n"


def record(entry: str) -> None:
    text = gr.RECORD.read_bytes().decode("utf-8")
    if "editions: []\n" in text:
        text = text.replace("editions: []\n", "editions:\n" + entry, 1)
    elif MARKER in text:
        text = text.replace(MARKER, entry + MARKER, 1)
    else:
        raise SystemExit(f"cut_edition: can't find where to add the edition in {gr.RECORD.name}: "
                         f"keep the line {MARKER!r} after the last edition")
    gr.RECORD.write_bytes(text.encode("utf-8"))


def upload(release: str, files: list[Path]) -> None:
    """Upload files to a Release in small batches, retrying what fails and skipping what is already there."""
    for _ in range(UPLOAD_PASSES):
        held = {a["name"] for a in json.loads(run("gh", "release", "view", release, "--repo", REPO,
                                                      "--json", "assets"))["assets"]}
        todo = [f for f in files if f.name not in held]
        if not todo:
            return
        for i in range(0, len(todo), UPLOAD_BATCH):
            batch = todo[i : i + UPLOAD_BATCH]
            try:
                run("gh", "release", "upload", release, "--repo", REPO, *[str(f) for f in batch], capture=False)
            except subprocess.CalledProcessError:
                print(f"cut_edition: a batch for {release} failed; it is tried again")
        print(f"cut_edition: {release}: a pass over {len(todo)} files done")
    held = {a["name"] for a in json.loads(run("gh", "release", "view", release, "--repo", REPO,
                                                  "--json", "assets"))["assets"]}
    left = [f.name for f in files if f.name not in held]
    if left:
        raise SystemExit(f"cut_edition: {len(left)} files aren't on {release} after {UPLOAD_PASSES} passes: "
                         + ", ".join(left[:5]))


def video_manifest() -> int:
    """Regenerate the video manifest: each video's deck link names the current edition."""
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_video_manifest.py")],
                          cwd=ROOT).returncode


def refresh_assets(eid: str) -> list[dict]:
    view = json.loads(run("gh", "release", "view", eid, "--repo", REPO, "--json", "assets"))
    assets = sorted(({"name": a["name"], "size": a["size"]} for a in view["assets"]), key=lambda a: a["name"].lower())
    gr.ASSETS.mkdir(parents=True, exist_ok=True)
    (gr.ASSETS / f"{eid}.json").write_bytes((json.dumps(assets, indent=1) + "\n").encode("utf-8"))
    print(f"cut_edition: {len(assets)} files recorded in data/edition-assets/{eid}.json")
    return assets


def expand(patterns: list[str]) -> list[Path]:
    files: list[Path] = []
    for pattern in patterns:
        matches = sorted(Path(p) for p in glob.glob(pattern, recursive=True))
        if not matches:
            raise SystemExit(f"cut_edition: --asset {pattern!r} matches no file")
        files += [m for m in matches if m.is_file()]
    names = [f.name for f in files]
    dupes = sorted({n for n in names if names.count(n) > 1})
    if dupes:
        raise SystemExit("cut_edition: two assets would share a name on the Release: " + ", ".join(dupes))
    too_big = [f.name for f in files if f.stat().st_size >= 2 * 1024 ** 3]
    if too_big:
        raise SystemExit("cut_edition: a release asset must be under 2 GiB: " + ", ".join(too_big))
    if len(files) > 900:
        raise SystemExit(f"cut_edition: {len(files)} assets; a Release holds at most 1,000, and the "
                         "edition workflow adds the Word editions: zip some of them")
    return files


def notes(eid: str, summary: str, drafted: dict[str, list[str]], release_name: str | None = None) -> str:
    label = gr.edition_label(eid)
    site = "https://whalermike.github.io/modernization-workbook"
    lines = [summary, ""]
    if release_name:
        lines += [f"{release_name} is the baseline edition: every book, guide and developer workbook is complete, "
                  "checked against every other book, and approved by the workbook's editor. It is not an "
                  "independent peer review.", ""]
    lines += [f"This Release keeps the files of edition {label} of the Federal Modernization Workbook: the Word "
             "editions of the books, the presentation decks, the narration audio and the videos, as built "
             f"from the tagged source. The site shows the current workbook; the [Archive]({site}/docs/about/archive.html) "
             "lists every edition and its files.", ""]
    if drafted:
        lines += [f"Changed in this edition: {len(drafted)} books, guides and developer workbooks "
                  "(see each one's version and revision history)."]
    lines += ["", "Not an official publication of any agency."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("edition", nargs="?", help="edition-YYYY.MM or edition-YYYY.MM.N")
    ap.add_argument("--summary", help="one or two sentences on what this edition is")
    ap.add_argument("--asset", action="append", default=[], help="a file or glob to attach (repeatable)")
    ap.add_argument("--decks", action="store_true",
                    help="attach every deck and narration-audio zip (fetch them first: deck_assets.py fetch --all)")
    ap.add_argument("--baseline", action="store_true",
                    help="cut the baseline edition: mark it `baseline: true`, name the Release (see --release-name) "
                         "and set every book, guide and workbook to Version 2.0")
    ap.add_argument("--release-name", metavar="NAME", default=None,
                    help='with --baseline, the Release name (default "Release 2.0"); the tag stays edition-YYYY.MM')
    ap.add_argument("--date", help="the edition's date (default: today)")
    ap.add_argument("--dry-run", action="store_true", help="print the entry and the plan; change nothing")
    ap.add_argument("--refresh-assets", metavar="EDITION", help="record an existing Release's file list and regenerate")
    args = ap.parse_args(argv)

    if args.refresh_assets:
        refresh_assets(args.refresh_assets)
        return gr.main([]) or video_manifest()

    eid = args.edition or ap.error("name the edition, for example edition-2026.10")
    if not gr.EDITION_ID.fullmatch(eid):
        ap.error(f"{eid}: an edition is edition-YYYY.MM or edition-YYYY.MM.N")
    if not args.summary:
        ap.error("--summary is required")
    release_name = None
    if args.release_name and not args.baseline:
        ap.error("--release-name goes with --baseline")
    if args.baseline:
        release_name = args.release_name or "Release 2.0"
        if not RELEASE_NAME.fullmatch(release_name):
            ap.error('--release-name looks like "Release 2.0"')
    units = gr.units()
    editions, _ = gr.load(units)
    if release_name and any(ed.get("baseline") is True for ed in editions):
        raise SystemExit("cut_edition: an edition is already marked baseline")
    if release_name:
        todo = sbs.classify(ROOT)
        left = len(todo["flip_chapters"]) + len(todo["flip_gated"])
        if left and not args.dry_run:
            raise SystemExit(f"cut_edition: {left} pages still say `status: draft` and are ready to flip. Merge "
                             "`python scripts/set_baseline_status.py --apply` first, so the tagged commit says Baseline")
        if left:
            print(f"cut_edition: {left} pages would still flip; merge set_baseline_status.py --apply before the real cut")
    if any(ed["id"] == eid for ed in editions):
        raise SystemExit(f"cut_edition: {eid} is already in data/editions.yml")
    git("fetch", "--quiet", "--tags", "origin", "main")
    if git("tag", "-l", eid) or git("ls-remote", "--tags", "origin", f"refs/tags/{eid}"):
        raise SystemExit(f"cut_edition: the tag {eid} already exists")
    commit = git("rev-parse", "origin/main")
    previous = editions[-1]["id"] if editions else None
    date = dt.date.fromisoformat(args.date) if args.date else dt.date.today()
    if editions and date < editions[-1]["date"]:
        raise SystemExit(f"cut_edition: {date} is before {previous}")
    drafted = draft_units(previous, commit, units)
    files = expand(args.asset)
    audio: list[Path] = []
    staging = ROOT / "_edition-decks"
    if args.decks and args.dry_run:
        print(f"cut_edition: --decks would attach {len(da.local_decks())} decks and {len(da.local_audio())} audio zips")
    elif args.decks:
        if staging.exists():
            shutil.rmtree(staging)
        packed = da.pack(staging)
        audio = [f for f in packed if f.name.endswith(da.AUDIO_ZIP)]
        files += [f for f in packed if not f.name.endswith(da.AUDIO_ZIP)]
        expand([str(f) for f in files])          # the same name and count guards over the edition's files
    entry = entry_text(eid, date, commit, args.summary, drafted, release_name)

    print(f"cut_edition: {eid} on origin/main {commit[:12]}, since {previous or 'the start'}: "
          f"{len(drafted)} of {len(units)} books, guides and workbooks changed; {len(files)} files to attach "
          f"({gr.size(sum(f.stat().st_size for f in files))})")
    if args.dry_run:
        print(f"cut_edition: Release title: {release_title(eid, release_name)}")
        print("\n" + entry)
        return 0

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
        fh.write(notes(eid, args.summary, drafted, release_name))
    run("gh", "release", "create", eid, "--repo", REPO, "--target", commit, "--latest=false",
        "--title", release_title(eid, release_name), "--notes-file", fh.name,
        capture=False)
    Path(fh.name).unlink()
    upload(eid, files)
    if audio:
        # The companion Release's tag doesn't start the "Edition files" workflow (edition.yml skips -audio).
        run("gh", "release", "create", da.audio_release(eid), "--repo", REPO, "--target", commit, "--latest=false",
            "--title", f"{release_title(eid, release_name)}: narration audio",
            "--notes", f"The narration audio for {eid}'s decks, one zip per deck, kept apart from the edition's "
                       "Release because a Release holds at most 1,000 files. `scripts/deck_assets.py fetch` puts it "
                       "back beside each deck, so a rebuild reuses the recorded narration.", capture=False)
        upload(da.audio_release(eid), audio)
    record(entry)
    refresh_assets(eid)
    if args.decks:
        da.verify(eid, da.audio_release(eid) if audio else None)
        da.links(check=False)
        shutil.rmtree(staging)
    code = gr.main([]) or video_manifest()
    print(f"cut_edition: done. Edit the change lines for {eid} in data/editions.yml if you like, wait for the "
          f"'Edition files' workflow to attach the Word editions, run `python scripts/cut_edition.py "
          f"--refresh-assets {eid}`, and open a pull request with data/, the regenerated pages and "
          f"docs/presentations/videos.json.")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
