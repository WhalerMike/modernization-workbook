"""Tests for scripts/check_narration_audio.py: a clip recorded from older text is reported, a current one isn't.

    python -m unittest discover -s scripts/tests -v
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_narration_audio as ca  # noqa: E402

SAID = {"1": [[0.1, 4.0, "H R creates the record."], [4.3, 5.0, "Entra I D follows it."]]}
SCRIPT = {1: "HR creates the record. Entra ID follows it."}


def problems(durations, sentences=SAID, script=SCRIPT, written=None):
    return [text for _, text in ca.compare(durations, sentences, script, written)]


class Length(unittest.TestCase):
    def test_a_clip_that_ends_with_its_last_sentence_passes(self):
        for length in (9.29, 9.30, 9.36, 9.38):
            self.assertEqual(problems({"1": length}), [])

    def test_a_clip_from_another_recording_fails_even_when_it_is_close(self):
        for length in (9.15, 9.45, 12.0, 5.0):       # 0.15 s short, 0.15 s long, and far off both ways
            found = problems({"1": length})
            self.assertEqual(len(found), 1)
            self.assertIn("another recording", found[0])

    def test_a_clip_without_timings_fails(self):
        self.assertIn("no sentence timings", problems({"1": 9.36}, sentences={})[0])


class Words(unittest.TestCase):
    def test_pronunciation_spellings_are_the_same_words(self):
        self.assertEqual(ca.words("The HR API is live"), ca.words("The H R A P I is lyve"))
        self.assertEqual(ca.words("where the rules live."), ca.words("where the rules liv."))

    def test_one_changed_word_fails(self):
        found = problems({"1": 9.36}, script={1: "HR creates the record. Entra ID leads it."})
        self.assertIn("the recording and the script differ", found[0])
        self.assertIn("follows", found[0])

    def test_a_script_behind_narration_json_fails(self):
        found = problems({"1": 9.36}, written={1: "Payroll creates the record. Entra ID follows it."})
        self.assertEqual(len(found), 1)
        self.assertIn("narration.json and the script differ", found[0])


class Built(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.nar = Path(self.tmp.name) / "narration_X"
        self.nar.mkdir()

    def mp4(self, seconds):
        (self.nar.parent / "X_Narrated.mp4").write_bytes(
            b"moov....mvhd" + struct.pack(">IIIII", 0, 0, 0, 1000, int(seconds * 1000)))

    def test_an_mp4_of_the_wrong_length_fails(self):
        self.mp4(13.4)                               # 9.4 s clip, 2 s transition, 2 s pause
        self.assertEqual(ca.built(self.nar, "X", {"1": 9.4}, False), [])
        self.mp4(15)
        self.assertIn("X_Narrated.mp4 is 15 s", ca.built(self.nar, "X", {"1": 9.4}, False)[0][1])

    def test_require_built_names_what_is_missing(self):
        found = " ".join(t for _, t in ca.built(self.nar, "X", {"1": 9.4}, True))
        for what in ("the narration audio", "X_Narrated.pptx", "X_Narrated.mp4"):
            self.assertIn(what, found)

    def test_clips_are_read_in_slide_order(self):
        deck = self.nar.parent / "X_Narrated.pptx"
        with zipfile.ZipFile(deck, "w") as z:
            z.writestr("ppt/presentation.xml", '<p:sldId id="1" r:id="rId9"/><p:sldId id="2" r:id="rId8"/>')
            z.writestr("ppt/_rels/presentation.xml.rels",
                       '<Relationship Id="rId8" Target="slides/slide1.xml"/><Relationship Id="rId9" Target="slides/slide2.xml"/>')
            for n in (1, 2):
                z.writestr(f"ppt/slides/_rels/slide{n}.xml.rels", f'<Relationship Id="rId1" Target="../media/media{n}.mp3"/>')
                z.writestr(f"ppt/media/media{n}.mp3", f"clip {n}")
        sha = lambda t: {hashlib.sha256(t.encode()).hexdigest()}
        self.assertEqual(ca.slide_clips(deck), {1: sha("clip 2"), 2: sha("clip 1")})


class Folder(unittest.TestCase):
    def test_main_fails_on_a_stale_deck_and_passes_a_current_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            nar = Path(tmp) / "narration_X"
            nar.mkdir()
            (nar / "sentences.json").write_text(json.dumps(SAID), encoding="utf-8")
            (nar.parent / "X_Narration_Script.md").write_text(f"# X\n\n## Slide 1 — One\n\n{SCRIPT[1]}\n", encoding="utf-8")
            for length, code in ((9.36, 0), (11.0, 1)):
                (nar / "durations.json").write_text(json.dumps({"1": length}), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(ca.main([tmp]), code)

    def test_a_known_stale_slide_passes_until_it_is_fixed_and_never_for_a_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            nar, listed = Path(tmp) / "deck-x" / "narration_X", Path(tmp) / "baseline.txt"
            nar.mkdir(parents=True)
            listed.write_text("# why\ndeck-x 1, 2\n", encoding="utf-8")
            self.assertEqual(ca.known_stale(listed.read_text(encoding="utf-8")), {("deck-x", 1), ("deck-x", 2)})
            listed.write_text("deck-x 1\n", encoding="utf-8")
            (nar / "sentences.json").write_text(json.dumps(SAID), encoding="utf-8")
            (nar.parent / "X_Narration_Script.md").write_text(f"# X\n\n## Slide 1 — One\n\n{SCRIPT[1]}\n", encoding="utf-8")
            with mock.patch.object(ca, "BASELINE", listed), contextlib.redirect_stdout(io.StringIO()):
                (nar / "durations.json").write_text(json.dumps({"1": 11.0}), encoding="utf-8")
                self.assertEqual(ca.main([str(nar.parent)]), 0)
                self.assertEqual(ca.main(["--clips-only", str(nar.parent)]), 1)
                (nar / "durations.json").write_text(json.dumps({"1": 9.36}), encoding="utf-8")
                self.assertEqual(ca.main([str(nar.parent)]), 1)

    def test_every_deck_in_the_repository_has_the_files_it_needs(self):
        for nar in ca.PRES.glob("*/narration_*/"):
            base = nar.name[len("narration_"):]
            if base not in ca.NO_TIMINGS:
                self.assertTrue((nar / "sentences.json").exists() and (nar / "durations.json").exists(), nar)


if __name__ == "__main__":
    unittest.main()
