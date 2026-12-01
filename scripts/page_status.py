#!/usr/bin/env python3
"""The one status a page shows its readers.

A page can carry three status fields: `review-status` (the owner's review,
kept by the review gate, scripts/source_watch/review_gate.py), `status` (the
edition: baseline or draft) and the older `research-status` (draft, in review,
proved, published). Readers see one label, worked out here in this order, so
a reviewed page can never say "Draft":

1. The review gate, for a page with `review-status` or on a gated path:
   - approved, and the body still matches `reviewed-sha256`: Reviewed;
   - approved, but the body has changed since: Changed since review;
   - pending, or gated with no review fields yet: Awaiting review.
2. The edition (`status:`): baseline reads Baseline edition, draft reads Draft.
3. `research-status`, only on a page with neither: draft reads Draft, in review
   reads Awaiting review, proved and published read Reviewed.

A page with none of them shows no label. scripts/newlook/build_context.py puts
the result in each page's context (_newlook/context/<page>.json), and
assets/research-banner.lua shows it: the label after the eyebrow above the
title, and a short callout at the top of the page when the reader should take
care (Draft, Awaiting review, Changed since review, or a review more than
REVIEW_DAYS old).

The gate's fingerprint covers the page body only, never the front matter, so
the status fields can change without reopening a review (scripts/tests/
test_page_status.py checks this).

    python scripts/page_status.py docs/books/guides/service-account-migration.md
    python scripts/page_status.py --counts      # labels across the published pages
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "source_watch"))
import review_gate  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
REVIEW_DAYS = 90

REVIEWED = "Reviewed"
CHANGED = "Changed since review"
AWAITING = "Awaiting review"
BASELINE = "Baseline edition"
DRAFT = "Draft"

TEXT = {
    DRAFT: "This page is a draft. It is still being written and has not been reviewed, so expect gaps and changes.",
    AWAITING: "This page is awaiting review. Its claims are sourced, but its analysis and the workbook's "
              "recommendations may change before the review is complete.",
    CHANGED: "This page was reviewed on {date} and has changed since. The changes are awaiting review.",
    "overdue": "Last reviewed {date}, more than {days} days ago: check its sources before relying on it.",
}

RESEARCH = {"draft": DRAFT, "in review": AWAITING, "proved": REVIEWED, "published": REVIEWED, "promoted": REVIEWED}


def _gated(root: Path) -> set[str]:
    return {p.relative_to(root).as_posix() for p in review_gate.gated_pages(root)}


def status(text: str, gated: bool = False, today: dt.date | None = None) -> dict | None:
    """The page's label, tone ("note" or "warning") and callout text (empty when none)."""
    meta = review_gate.fields(text)
    review = (meta.get("review-status") or "").lower()
    date = meta.get("last-reviewed", "")
    label = None
    if review or gated:
        if review == "approved":
            stamped = meta.get("reviewed-sha256", "")
            label = REVIEWED if stamped and stamped == review_gate.body_sha256(text) else CHANGED
        else:
            label = AWAITING
    elif (meta.get("status") or "").lower() in ("baseline", "draft"):
        label = BASELINE if meta["status"].lower() == "baseline" else DRAFT
    elif (meta.get("research-status") or "").lower():
        label = RESEARCH.get(meta["research-status"].lower(), AWAITING)
    if label is None:
        return None
    callout, tone = "", "note"
    if label == DRAFT:
        callout, tone = TEXT[DRAFT], "warning"
    elif label == AWAITING:
        callout = TEXT[AWAITING]
    elif label == CHANGED:
        callout = TEXT[CHANGED].format(date=date or "an unrecorded date")
    elif label == REVIEWED and date:
        try:
            age = ((today or dt.date.today()) - dt.date.fromisoformat(date[:10])).days
        except ValueError:
            age = 0
        if age > REVIEW_DAYS:
            callout, tone = TEXT["overdue"].format(date=date[:10], days=REVIEW_DAYS), "warning"
    return {"label": label, "tone": tone, "text": callout, "reviewed": date[:10] if label != AWAITING else ""}


class Statuses:
    """Status of many pages under one root, sharing the gate's page list."""

    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        self.gated = _gated(root)

    def of(self, rel: str) -> dict | None:
        path = self.root / rel
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            return None
        return status(text, gated=rel in self.gated)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("pages", nargs="*", help="pages to show, relative to the repository")
    ap.add_argument("--counts", action="store_true", help="count the labels across the published pages")
    args = ap.parse_args(argv)
    st = Statuses(ROOT)
    if args.counts:
        sys.path.insert(0, str(ROOT / "scripts" / "newlook"))
        import build_context  # noqa: E402
        pages = build_context.Site.__new__(build_context.Site)
        pages.root = ROOT
        counts = collections.Counter((st.of(p) or {}).get("label", "(no label)") for p in pages._pages())
        for k, v in sorted(counts.items()):
            print(f"{k}: {v}")
        return 0
    for p in args.pages:
        print(f"{p}: {st.of(Path(p).as_posix())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
