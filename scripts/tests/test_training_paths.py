"""The training paths' suggested order and Watch first boxes (data/training-paths.yml, scripts/training_paths.py)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import training_paths as tp  # noqa: E402


class TrainingPaths(unittest.TestCase):
    def test_every_path_folder_is_listed(self):
        paths, _ = tp.load()
        listed = {p["page"].split("#")[0] for p in paths}
        on_disk = {p.relative_to(tp.ROOT).as_posix() for p in (tp.ROOT / "docs/training").glob("*/index.md")
                   if not p.parent.name.startswith("_")}
        self.assertEqual(on_disk - listed, set(), "add each learning path to data/training-paths.yml")

    def test_the_sidebar_follows_the_order_and_lists_modules_by_glob(self):
        import yaml
        cfg = yaml.safe_load((tp.ROOT / "_quarto.yml").read_text(encoding="utf-8"))
        bar = next(b for b in cfg["website"]["sidebar"] if b.get("id") == "training")
        sections = [c for c in bar["contents"] if isinstance(c, dict) and str(c.get("section", "")).endswith("learning path")]
        paths, _ = tp.load()
        want = [p["page"].split("#")[0] for p in paths]
        have = [s.get("href", "docs/training/index.md") for s in sections]
        self.assertEqual(have, want, "the Training sidebar lists the paths in data/training-paths.yml's order")
        for s in sections:
            if "href" in s:   # a path with its own folder: its modules come from a glob, so none can fall out
                self.assertEqual(s["contents"], [{"auto": s["href"].replace("index.md", "*.md")}], s["section"])

    def test_pages_are_current(self):
        files, problems = tp.build()
        self.assertEqual(problems, [])
        stale = [p for p, t in files.items() if p.read_bytes().decode("utf-8") != t]
        self.assertEqual(stale, [], "run python scripts/training_paths.py")

    def test_no_box_sits_inside_another_block(self):
        # Quarto's Word render fails on a callout inside a callout.
        for page in {p["page"].split("#")[0] for p in tp.load()[0]}:
            depth = 0
            for line in (tp.ROOT / page).read_text(encoding="utf-8").split("\n"):
                if line.startswith("<!-- watch-first :begin"):
                    self.assertEqual(depth, 0, f"{page}: the Watch first box is inside a ::: block")
                if line.startswith(":::"):
                    depth = depth + 1 if line.strip() != ":::" else max(depth - 1, 0)

    def test_a_wrong_count_is_caught(self):
        self.assertEqual(tp.stated_counts("Ten modules on it", "X", 10, "page"), [])
        self.assertTrue(tp.stated_counts("Nine modules on it", "X", 10, "page"))

    def test_a_hand_written_watch_first_is_caught(self):
        self.assertTrue(tp.HAND.search("**Watch first.** The deck"))
        self.assertTrue(tp.HAND.search("## Watch first (optional)"))

    def test_the_box_goes_before_the_first_heading_outside_a_callout(self):
        md = "# T\n\nIntro.\n\n::: {.callout-note}\n## Inside\nText.\n:::\n\n## Who\n"
        out = tp.place(md, "watch-first", "BLOCK\n\n", None)
        self.assertLess(out.index(":::\n\nBLOCK"), out.index("## Who"))


if __name__ == "__main__":
    unittest.main()
