#!/usr/bin/env python3
"""Check that every narrated slide's audio says the slide's current narration.

A deck's narration is recorded one slide at a time (presentations/_build/narrate.py), so a
slide whose text changed but whose clip was kept plays the older wording while the captions
show the new one. This check finds that from the files in git, with no audio needed:

  - length: each clip's length (durations.json) matches the end of its last recorded
    sentence (sentences.json). A clip ends within 0.1 s after it; any further
    apart means the audio and the timings come from different recordings.
  - words: the recorded sentences say what <Base>_Narration_Script.md says, and the script
    says what narration.json says, where the deck has one. Spelling changes that only
    steer the pronunciation ("H R" for "HR") don't count.

When the built files are in the deck's folder it also checks them, which is the step to run
before an MP4 is uploaded:

  - each MP3 is as long as durations.json says,
  - the narrated deck plays exactly those MP3s, and
  - the MP4 is as long as the clips and the slides' pauses add up to.

Slides known to be stale are listed in data/narration-audio-baseline.txt, so the check can run before they're all
recorded again. A listed slide that is fixed must be taken off the list. --clips-only and --require-built ignore the
list: nothing on it may be built or uploaded.

    python scripts/check_narration_audio.py                          # every deck
    python scripts/check_narration_audio.py presentations/b02-identity ...
    python scripts/check_narration_audio.py --require-built presentations/b02-identity   # before an upload
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRES = ROOT / "presentations"
BASELINE = ROOT / "data" / "narration-audio-baseline.txt"
sys.path.insert(0, str(PRES / "_build"))

import narrate  # noqa: E402

# Seconds from the last sentence's end to the clip's end. In all 4,900 slides recorded by December 2026 a matching
# pair was between -0.01 and 0.08; every slide outside it turned out to be another recording.
GAP = (-0.02, 0.10)
MP4_PER_SLIDE = 4.0    # build_narrated.ps1: a 2 s transition and a 2 s pause around each clip
MP4_TOLERANCE = 0.15   # seconds a slide, on average

# Recorded before narrate.py kept sentence timings, so their clips can't be compared with their text.
NO_TIMINGS = {"HR_Driven_Identity_AnyAgency", "HR_Driven_Identity_Exec_AnyAgency"}

# Words an earlier set of spoken-form rules left as written, and what today's rules say.
SAME = [(r"\b(?:lyve|liv)\b", "live"), (r"\b201 3\b", "two oh one three")]
SCRIPT_SLIDE = re.compile(r"^## Slide (\d+) — [^\n]*\n(.*?)(?=^## Slide \d+ — |\Z)", re.S | re.M)


def words(text: str) -> str:
    """The words as the voice says them, so text from before and after a pronunciation fix compares equal."""
    text = " ".join(re.findall(r"[a-z0-9]+", narrate.spoken(text).lower()))
    for pat, rep in SAME:
        text = re.sub(pat, rep, text)
    return text


def script_text(path: Path) -> dict[int, str]:
    return {int(n): body.strip() for n, body in SCRIPT_SLIDE.findall(path.read_text(encoding="utf-8"))}


def written_text(path: Path) -> dict[int, str]:
    """narration.json's text with the first-use rules narrate.py applies when it records."""
    introduced, out = set(), {}
    for e in sorted(json.loads(path.read_text(encoding="utf-8")), key=lambda e: int(e["slide"])):
        text = narrate.name_workbook(narrate.expand_first(e["say"].strip(), introduced), introduced)
        if e["title"].startswith("More modernizations"):
            text = re.sub(r"^Leave up during questions.*?\n", "", text).strip()
        out[int(e["slide"])] = text
    return out


def first_difference(a: str, b: str) -> str:
    x, y = a.split(), b.split()
    i = next((i for i, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
    return f"\"{' '.join(x[max(0, i - 2):i + 5])}\" / \"{' '.join(y[max(0, i - 2):i + 5])}\""


def compare(durations: dict, sentences: dict, script: dict[int, str], written: dict[int, str] | None) -> list[tuple[int, str]]:
    """(slide, problem) from the files in git."""
    out = []
    for k in sorted(durations, key=int):
        i, said = int(k), sentences.get(k)
        if not said:
            out.append((i, "no sentence timings: record it again"))
            continue
        end = said[-1][0] + said[-1][1]
        if not GAP[0] <= round(durations[k] - end, 3) <= GAP[1]:
            out.append((i, f"the clip is {durations[k]:.2f} s but its sentences end at {end:.2f} s: "
                           "the audio is from another recording"))
        if i not in script:
            out.append((i, "not in the narration script"))
            continue
        a, b = words(" ".join(s[2] for s in said)), words(script[i])
        if a != b:
            out.append((i, f"the recording and the script differ: {first_difference(a, b)}"))
        if written is not None:
            c = words(written.get(i, ""))
            if c != b:
                out.append((i, f"narration.json and the script differ: {first_difference(c, b)}"))
    return out


def known_stale(text: str) -> set[tuple[str, int]]:
    """(deck folder, slide) pairs from the baseline: one "<deck folder> <slide>, <slide>..." line a deck."""
    out = set()
    for line in text.splitlines():
        line = line.split("#")[0].strip()
        if line:
            deck, slides = line.split(None, 1)
            out |= {(deck, int(n)) for n in slides.replace(",", " ").split()}
    return out


def mp4_seconds(path: Path) -> float:
    data = path.read_bytes()
    i = data.rfind(b"mvhd")
    if i < 0:
        raise ValueError("no mvhd box")
    if data[i + 4] == 1:
        scale, length = struct.unpack(">IQ", data[i + 24:i + 36])
    else:
        scale, length = struct.unpack(">II", data[i + 16:i + 24])
    return length / scale


def slide_clips(deck: Path) -> dict[int, set[str]]:
    """sha256 of the media each slide of a narrated deck plays, in slide order."""
    out = {}
    with zipfile.ZipFile(deck) as z:
        rels = dict((m["Id"], m["Target"]) for m in (
            dict(re.findall(r'(\w+)="([^"]*)"', t)) for t in
            re.findall(r"<Relationship [^>]*>", z.read("ppt/_rels/presentation.xml.rels").decode("utf-8"))))
        order = re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', z.read("ppt/presentation.xml").decode("utf-8"))
        for i, rid in enumerate(order, 1):
            name = rels[rid].rsplit("/", 1)[-1]
            media = set(re.findall(r'Target="\.\./(media/[^"]+\.(?:mp3|m4a|wav))"',
                                   z.read(f"ppt/slides/_rels/{name}.rels").decode("utf-8"), re.I))
            out[i] = {hashlib.sha256(z.read("ppt/" + m)).hexdigest() for m in media}
    return out


def built(nar: Path, base: str, durations: dict, required: bool, clips_only: bool = False) -> list[tuple[int, str]]:
    """(slide, problem) from the MP3s, the narrated deck and the MP4, where they are here. Slide 0 is the whole deck."""
    out, clips = [], {int(k): nar / f"slide{int(k):02d}.mp3" for k in durations}
    here = {i: p for i, p in clips.items() if p.exists()}
    if here:
        from mutagen.mp3 import MP3
        for i, p in clips.items():
            if i not in here:
                out.append((i, f"{p.name} is missing"))
                continue
            length = MP3(p).info.length
            if abs(length - durations[str(i)]) > 0.02:
                out.append((i, f"{p.name} is {length:.2f} s, not the {durations[str(i)]:.2f} s in durations.json"))
    if clips_only:
        return out
    deck, mp4 = nar.parent / f"{base}_Narrated.pptx", nar.parent / f"{base}_Narrated.mp4"
    if deck.exists() and here:
        played = slide_clips(deck)
        if len(played) != len(durations):
            out.append((0, f"{deck.name} has {len(played)} slides, not {len(durations)}"))
        for i, p in here.items():
            if hashlib.sha256(p.read_bytes()).hexdigest() not in played.get(i, set()):
                out.append((i, f"{deck.name} doesn't play this folder's {p.name}"))
    if mp4.exists():
        length, want = mp4_seconds(mp4), sum(durations.values()) + MP4_PER_SLIDE * len(durations)
        if abs(length - want) > MP4_TOLERANCE * len(durations):
            out.append((0, f"{mp4.name} is {length:.0f} s, not the {want:.0f} s its clips add up to"))
    if required:
        out += [(0, f"{what} is not here") for what, ok in (
            ("the narration audio", len(here) == len(clips)), (deck.name, deck.exists()), (mp4.name, mp4.exists())) if not ok]
    return out


def check(nar: Path, required: bool = False, clips_only: bool = False) -> list[tuple[int, str]]:
    base = nar.name[len("narration_"):]
    if base in NO_TIMINGS:
        return []
    for f in (nar / "durations.json", nar / "sentences.json", nar.parent / f"{base}_Narration_Script.md"):
        if not f.exists():
            return [(0, f"{f.name} is missing")]
    durations = json.loads((nar / "durations.json").read_text(encoding="utf-8"))
    sentences = json.loads((nar / "sentences.json").read_text(encoding="utf-8"))
    written = nar.parent / "narration.json"
    out = compare(durations, sentences, script_text(nar.parent / f"{base}_Narration_Script.md"),
                  written_text(written) if written.exists() else None)
    return out + built(nar, base, durations, required, clips_only)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("folders", nargs="*", type=Path, help="deck folders (default: every deck)")
    ap.add_argument("--require-built", action="store_true", help="fail unless the MP3s, the narrated deck and the MP4 are here")
    ap.add_argument("--clips-only", action="store_true",
                    help="leave out the narrated deck and the MP4 (build_narrated.ps1 runs this before it rebuilds them)")
    args = ap.parse_args(argv)
    folders = [f.resolve() for f in args.folders] or sorted(p for p in PRES.iterdir() if p.is_dir())
    recordings = [n for f in folders for n in sorted(f.glob("narration_*")) if n.is_dir()]
    if args.folders and not recordings:
        print("narration audio: no narration folder in " + ", ".join(str(f) for f in args.folders), file=sys.stderr)
        return 1
    strict = args.clips_only or args.require_built
    known = known_stale(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() and not strict else set()
    bad, held = 0, 0
    for nar in recordings:
        deck = nar.parent.name
        problems = check(nar, args.require_built, args.clips_only)
        stale = {(deck, slide) for slide, _ in problems}
        held += len(stale & known)
        shown = [(slide, text) for slide, text in problems if (deck, slide) not in known]
        shown += [(slide, "matches its text now: take it off data/narration-audio-baseline.txt")
                  for d, slide in sorted(known - stale) if d == deck]
        bad += bool(shown)
        for slide, text in shown:
            print(f"{deck}{f' slide {slide}' if slide else ''}: {text}")
    if held:
        print(f"narration audio: {held} slide(s) known to be stale are on data/narration-audio-baseline.txt")
    print(f"narration audio: {len(recordings)} deck(s) checked, {bad} with a problem")
    if bad:
        print("Delete the MP3s of the slides named, run narrate.py, captions.py and build_narrated.ps1 again, and export "
              "the MP4 (presentations/_build/README.md).")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
