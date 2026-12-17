"""Turn the deck's speaker notes into per-slide narration audio (edge-tts neural voice).

Writes, next to the deck:
  narration/slideNN.mp3       one clip per slide
  narration/durations.json    seconds per clip
  narration/sentences.json    sentence timings per clip, [start s, duration s, spoken text] (for captions.py)
  <deck>_Narration_Script.md   the clean spoken script (practice copy)
"""
import asyncio
import json
import re
import sys
from pathlib import Path

VOICE = "en-US-AndrewNeural"
RATE = "+0%"

# Spoken-form fixes (applied only to the audio text, not the practice script).
PHON = [
    (r"\bPIN\b", "pin"), (r"\bSASE\b", "sassy"), (r"\bICAM\b", "eye-cam"), (r"\bPIV\b", "piv"), (r"\bHRIT\b", "H R I T"),
    (r"\bSCIM\b", "skim"), (r"\bSIEM\b", "sim"), (r"\bPIM\b", "pim"), (r"\bSCuBA\b", "scuba"),
    (r"\bConMon\b", "con-mon"),(r"\bCOR\b", "C O R"), (r"\bSF-50\b", "S F fifty"),
    (r"\bM-25-21\b", "M twenty-five twenty-one"), (r"\bM-22-09\b", "M twenty-two oh-nine"), (r"\bM-19-17\b", "M nineteen seventeen"), (r"\bM-19-26\b", "M nineteen twenty-six"),
    (r"\bSP 800-207\b", "special publication eight hundred two-oh-seven"), (r"\b800-207\b", "eight hundred two-oh-seven"),
    (r"\bAC-2\b", "A C two"), (r"\bPS-4\b", "P S four"), (r"\bPS-5\b", "P S five"), (r"\bIA-4\b", "I A four"), (r"\bSI-12\b", "S I twelve"),
    (r"\bTIC 3\.0\b", "tick three point oh"), (r"\bBOD 25-01\b", "B O D twenty-five oh-one"), (r"\bFedRAMP 20x\b", "fed-ramp twenty X"),
    (r"\bOMB/OPM\b", "O M B and O P M"), (r"\bHCM\b", "H C M"), (r"\bEHRI\b", "E H R I"), (r"\beOPF\b", "E O P F"),
    (r"\bIAL\b", "I A L"), (r"\bAAL\b", "A A L"), (r"\bAD\b", "A D"), (r"\bDDI\b", "D D I"), (r"\bGPO\b", "G P O"),
    (r"\bSOA\b", "S O A"), (r"\bPIA\b", "P I A"), (r"\bSORNs\b", "sorns"), (r"\bSORN\b", "sorn"), (r"\bNOA\b", "N O A"),
    (r"\b100 series\b", "one hundred series"), (r"\b200 series\b", "two hundred series"), (r"\b300 series\b", "three hundred series"),
    (r"\b400 series\b", "four hundred series"), (r"\b500 series\b", "five hundred series"), (r"\b700 series\b", "seven hundred series"),
    (r"\bNTLM\b", "N T L M"), (r"\bLDAP\b", "el-dap"), (r"\bOUs\b", "O U's"), (r"\bOU\b", "O U"), (r"\bAUs\b", "A U's"),
    (r"\bUPN\b", "U P N"), (r"\bOIDC\b", "O I D C"), (r"\bSAML\b", "sam-ul"), (r"\bAD CS\b", "A D C S"), (r"\bMFA\b", "M F A"),
    (r"\bFIDO2\b", "fido two"), (r"\bPAWs?\b", "P A W"), (r"\bDNS\b", "D N S"), (r"\bCISA\b", "sis-uh"), (r"\bZTMM\b", "Z T M M"),
    (r"\bNIST\b", "nist"), (r"\bOMB\b", "O M B"), (r"\bFedRAMP\b", "fed-ramp"), (r"\bGCC\b", "G C C"), (r"\bPKI\b", "P K I"),
    (r"\bRADIUS\b", "radius"), (r"\bDFS\b", "D F S"), (r"\bIPAM\b", "eye-pam"), (r"\bFSMO\b", "fizz-mo"), (r"\bRBAC\b", "R-back"),
    (r"\bISSO\b", "I S S O"), (r"\bCIO\b", "C I O"), (r"\bCISO\b", "see-so"), (r"\bSSOT\b", "S S O T"), (r"\bB2B\b", "B to B"),
    (r"\bSP 800-53\b", "special publication eight hundred fifty-three"), (r"\bIA-2\(6\)", "I A two, enhancement six"),
    (r"\bAC-6\(7\)", "A C six, enhancement seven"), (r"\bAC-2\b", "A C two"),
    # "live" is two words: the adjective /laɪv/ ("the live configuration", "is live", "go-live") is respelled
    # "lyve", the verb /lɪv/ ("rules live in", "where files live.") "liv". The adjective rules run first.
    (r"\b([Gg]o|goes|going|went|gone)([- ])live\b", r"\1\2lyve"),
    (r"\b(is|are|was|were|be|been|being|isn't|aren't|wasn't|weren't|stay|stays|stayed|remain|remains|remained)"
     r"(\s+(?:still|now|already|not|fully|actually)\s+|\s+)live\b", r"\1\2lyve"),
    (r"\b(secured and|checked|problem|governor) live\b", r"\1 lyve"),
    (r"\b([Ll])ive(?= (?:configuration|environment|entries|entry|inventory|evidence|video|status|systems?|production|"
     r"workloads?|settings?|rules?|estate|tenants?|data|traffic|discussion|Azure|Graph|demos?|sessions?|migration|cutover|"
     r"dashboards?|quer(?:y|ies)|tests?|feeds?|sites?|users?|servers?|networks?|records?|events?|views?|copy|version|runs?|"
     r"links?|streams?|presentations?|meetings?|calls?|deployments?|services?|apps?|applications?|certificates?|zones?|DNS|"
     r"director(?:y|ies)|forests?|fleet|endpoints?|devices?|accounts?|policy|policies|subscriptions?|resources?|objects?)\b)",
     r"\1yve"),
    (r"\bto-live\b", "to-liv"),
    (r"\b([Ll])ive(?= (?:in|on|under|above|below|with|as|side|there|here|inside|outside|within|alongside|together|only|"
     r"for|is)\b|[.,;:?!\"]|$)", r"\1iv"),
    # Added for the developer workbook chapter tours.
    (r"\bIDs\b", "I D's"), (r"\bID\b", "I D"), (r"\bAPIs\b", "A P I's"), (r"\bAPI\b", "A P I"), (r"\bUS\b", "U S"),
    (r"\bJSON\b", "jay-son"), (r"\bDoD\b", "D O D"), (r"\bREADME\b", "read me"), (r"\bHR\b", "H R"),
    (r"\bSDKs\b", "S D K's"), (r"\bSDK\b", "S D K"), (r"\bSQL\b", "sequel"), (r"\bANDed\b", "and-ed"),
    (r"\bISSOs\b", "I S S O's"), (r"\bPRV\b", "P R V"), (r"\bIPv6\b", "I P version six"), (r"\bAI\b", "A I"), (r"\bKQL\b", "K Q L"), (r"\bCSV\b", "C S V"),
    # Added for the Reference Tab and External Partner Identity decks.
    (r"\bSP 800-37\b", "special publication eight hundred thirty-seven"),
    (r"\bSP 800-63C-4\b", "special publication eight hundred sixty-three C, revision four"),
    (r"\bSP 800-63-4\b", "special publication eight hundred sixty-three, revision four"),
    (r"\bFIPS 201-3\b", "fips two-oh-one-three"), (r"\bM-22-18\b", "M twenty-two eighteen"),
    (r"\bM-26-05\b", "M twenty-six oh-five"), (r"\bM-26-10\b", "M twenty-six ten"), (r"\bFICAM\b", "fye-cam"),
    (r"\bFAL\b", "F A L"), (r"\bKSIs\b", "K S I's"), (r"\bKSI\b", "K S I"), (r"\bGRS 3\.2\b", "G R S three point two"),
    (r"—", ", "),
]


# Spell out an abbreviation the first time a deck uses it: "organizational units (OUs)", then "OUs".
EXPAND = {"OU": ("organizational unit", "organizational units"), "AU": ("administrative unit", "administrative units")}


def expand_first(text: str, introduced: set) -> str:
    for ab, (one, many) in EXPAND.items():
        if ab in introduced:
            continue
        m = re.search(rf"\b{ab}(s?)\b(?!-\d)", text)  # not a control ID such as AU-12
        if not m:
            continue
        introduced.add(ab)
        if re.search(rf"{one}s?\s*\(\s*{ab}s?\s*\)", text, re.I):  # already written out
            continue
        full = (many if m.group(1) else one) + f" ({ab}{m.group(1)})"
        text = text[:m.start()] + full + text[m.end():]
    return text


# Name the workbook once per deck, at its first book reference: "the Federal Modernization Workbook's
# Book 08". Later slides say just "Book 08", which reads naturally. A deck whose narration names the
# workbook itself is left alone.
WORKBOOK = "Federal Modernization Workbook"


def name_workbook(text: str, introduced: set) -> str:
    if "workbook" in introduced:
        return text
    if WORKBOOK in text:
        introduced.add("workbook")
        return text
    m = re.search(r"\bBooks? \d\d\b", text)
    if not m:
        return text
    introduced.add("workbook")
    before = text[:m.start()]
    if re.search(r"\b[Tt]he $", before):  # "the Book 08 deck" -> "the Federal Modernization Workbook's Book 08 deck"
        return before + f"{WORKBOOK}'s " + text[m.start():]
    lead = "The" if re.search(r"(^|[.!?]\s+|\n)$", before) else "the"
    return before + f"{lead} {WORKBOOK}'s " + text[m.start():]


def clean(notes: str) -> str:
    t = re.sub(r"^\[[^\]]*\]\s*", "", notes.strip())          # timing cue
    # Only the narration is spoken: a Workbook reference, the Detail block (the full speaker-note
    # detail) and the Sources line stay in the notes.
    t = re.split(r"\n\n(?:Workbook|Detail|Sources):", t)[0]
    t = re.sub(r"\n?\[[^\]]*\]\s*$", "", t.strip())             # trailing [Stop by 15:00.]
    t = re.sub(r"\n\([^)]*\)\s*$", "", t.strip())                # trailing (Verify ...)
    t = re.sub(r"\s*\((Confirm|Verify)[^)]*\)", "", t)          # inline (Confirm ...)
    return t.strip()


def spoken(text: str) -> str:
    for pat, rep in PHON:
        text = re.sub(pat, rep, text)
    return text


async def synth(text: str, mp3: Path) -> list:
    """Write one clip; return its sentence timings as [start s, duration s, spoken text] (for captions)."""
    import edge_tts  # only a recording needs it; audio_check.py reads the rules above without it

    sents = []
    with open(mp3, "wb") as f:
        async for ch in edge_tts.Communicate(text, VOICE, rate=RATE, boundary="SentenceBoundary").stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "SentenceBoundary":
                sents.append([round(ch["offset"] / 1e7, 3), round(ch["duration"] / 1e7, 3), ch["text"]])
    return sents


def narration(prs, deck: Path) -> list[tuple[int, str, str]]:
    """(slide, title, text) for each narrated slide: what the voice says, before the spoken-form fixes."""
    introduced = set()
    # Spoken narration written for the deck (narration.json next to it): one entry per narrated slide,
    # {"slide": n, "title": "...", "say": "..."}. When it exists, the voice says that instead of the
    # speaker notes, which keep their full detail for presenters. The title must match the slide's, so
    # a deck rebuilt with slides added or moved fails loudly instead of narrating the wrong slide.
    spoken_file = deck.parent / "narration.json"
    say, out = {}, []
    if spoken_file.exists():
        for e in json.loads(spoken_file.read_text(encoding="utf-8")):
            say[int(e["slide"])] = e
    for i, slide in enumerate(prs.slides, 1):
        title = next((sh.text_frame.text for sh in slide.shapes if sh.is_placeholder and sh.placeholder_format.idx == 0 and sh.has_text_frame), None)             or next((sh.text_frame.text for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip()), f"Slide {i}")
        if title.strip() == "Backup":  # executive cut: the backup section is not narrated
            break
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        if say:
            entry = say.get(i)
            if not entry:
                raise SystemExit(f"narration.json has no entry for slide {i}: {title!r}")
            if " ".join(entry["title"].split()) != " ".join(title.split()):
                raise SystemExit(f"narration.json slide {i} title {entry['title']!r} doesn't match {title!r}")
            text = entry["say"].strip()
        else:
            text = clean(notes)
        text = expand_first(text, introduced)
        text = name_workbook(text, introduced)
        if title.startswith("More modernizations"):  # teaser: drop the stage direction
            text = re.sub(r"^Leave up during questions.*?\n", "", text).strip()
        out.append((i, title, text))
    return out


async def main(deck: Path):
    from mutagen.mp3 import MP3
    from pptx import Presentation

    out = deck.parent / f"narration_{deck.stem}"
    out.mkdir(exist_ok=True)
    timing_file = out / "sentences.json"
    timings = json.loads(timing_file.read_text(encoding="utf-8")) if timing_file.exists() else {}
    prs = Presentation(deck)
    script, durations = [f"# {prs.core_properties.title or deck.stem} — narration script (practice copy)\n"], {}
    for i, title, text in narration(prs, deck):
        script.append(f"\n## Slide {i} — {title}\n\n{text}\n")
        mp3 = out / f"slide{i:02d}.mp3"
        # A clip is re-recorded if it is missing, truncated, or has no sentence timings (captions need them).
        if not (mp3.exists() and mp3.stat().st_size > 10000 and str(i) in timings):
            for attempt in range(5):
                try:
                    # A hung request to the voice service fails here and retries, not at the outer timeout.
                    timings[str(i)] = await asyncio.wait_for(synth(spoken(text), mp3), timeout=180)
                    secs = MP3(mp3).info.length
                    if secs < 0.2 * len(text.split()):  # truncated stream (normal ~0.3-0.43 s/word; truncations ~0.1)
                        raise RuntimeError(f"truncated: {secs:.1f}s for {len(text.split())} words")
                    break
                except Exception as e:
                    print(f"  slide {i} attempt {attempt + 1} failed: {e}; retrying")
                    await asyncio.sleep(5 * (attempt + 1))
            else:
                raise SystemExit(f"slide {i}: no audio after retries")
            # Save progress after every clip, so a run that is stopped resumes here instead of re-recording.
            timing_file.write_text(json.dumps(timings, indent=1), encoding="utf-8")
        durations[i] = round(MP3(mp3).info.length, 2)
        print(f"slide {i:2d}: {durations[i]:6.1f}s  {title[:60]}")
    (out / "durations.json").write_text(json.dumps(durations, indent=1), encoding="utf-8")
    timings = {k: v for k, v in timings.items() if int(k) in durations}
    (out / "sentences.json").write_text(json.dumps(timings, indent=1), encoding="utf-8")
    (deck.parent / f"{deck.stem}_Narration_Script.md").write_text("".join(script), encoding="utf-8")
    last = max(durations)
    total = sum(v for k, v in durations.items() if k != last)
    print(f"total (without teaser): {total/60:.1f} min; with teaser: {sum(durations.values())/60:.1f} min")


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1])))
