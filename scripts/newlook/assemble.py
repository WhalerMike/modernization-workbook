#!/usr/bin/env python3
"""Put the two site builds together for GitHub Pages, and check that no address breaks.

The deploy workflow (.github/workflows/quarto-pages.yml) builds the site twice,
in parallel, from the same source pages:

- the current design (scripts/newlook/render.py, _site-newlook/), published at
  the site root;
- the previous design (_quarto.yml with the _quarto-classic.yml profile, _site/),
  with everything the workflow builds after its render: the Word editions,
  per-page Word files, kit zips, the exports for AI tools and the search index.

This script writes the site to publish (--out):

1. The current design at the root.
2. Every file the previous design's build published at the root that the current
   design doesn't have (downloads, Word files, kit zips, Markdown copies, llms.txt
   and the rest), copied to the same path, so every address the root served before
   still resolves. Its search index (pagefind/) isn't copied: the root has its own.
3. The previous design under classic/: its pages, styles, scripts, data files and
   search index. Its images, videos, PDFs, downloads and other large files are
   served once, from the root: links and sources in its pages to a file classic/
   doesn't keep point to the same file at the root instead. (Pages has a 1 GB limit;
   a second copy of every download would pass it.)
4. Under new-look/, where the current design was previewed: a page at every
   address it published that forwards to the same page at the root.

Then it compares the addresses before and after. "Before" is the layout the
workflow published until now: the previous design's build at the root and the
current design's under new-look/. Every address the root served must still
resolve, and every page under new-look/ must forward; the script exits 1 if one
doesn't. It writes a Markdown report (--report) of every address that changes.

    python scripts/newlook/assemble.py --classic _site --newlook _site-newlook --out _site-pages --report url-diff.md
"""

from __future__ import annotations

import argparse
import html as htmllib
import os
import posixpath
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

SITE_URL = "https://whalermike.github.io/modernization-workbook/"
CLASSIC = "classic"
PREVIEW = "new-look"
# The previous design's search index: the root has the current design's own.
NOT_FILLED = ("pagefind/",)
# What classic/ keeps: pages, styles, scripts, data files, Quarto's libraries and its search index.
KEEP_EXT = (".html", ".css", ".js", ".json", ".mjs")
KEEP_DIRS = ("site_libs/", "pagefind/")
ATTR = re.compile(r'(\s(?:href|src|action|poster|data-src)=")([^"#?:]*)((?:[?#][^"]*)?")')
SRCSET = re.compile(r'(\ssrcset=")([^"]*)(")')
CSS_URL = re.compile(r"""(url\(\s*['"]?)([^'")#?:]+)([?#][^'")]*)?(['"]?\s*\))""")
STUB_MARK = "<!-- assemble.py: forwards to the site root -->"
STUB = """<!DOCTYPE html>
{mark}
<html lang="en"><head><meta charset="utf-8">
<title>Moved: {title}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={href}">
<script>window.location.replace({js} + window.location.search + window.location.hash);</script>
</head><body><p>This page is now at <a href="{href}">{url}</a>.</p></body></html>
"""


def files(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


def keep_in_classic(rel: str) -> bool:
    return rel.endswith(KEEP_EXT) or rel.startswith(KEEP_DIRS)


def to_root(html: str, page: str, kept: set[str]) -> tuple[str, int]:
    """In a page published at classic/<page>, point relative links to files classic/ doesn't keep
    at the same file at the site root."""
    base = posixpath.dirname(page)
    n = 0

    def fix(url: str) -> str:
        nonlocal n
        if not url or url.startswith(("/", "data:", "mailto:", "javascript:")) or url.endswith("/"):
            return url
        target = posixpath.normpath(posixpath.join(base, url))
        if target.startswith("..") or target in kept or target == ".":
            return url
        n += 1
        return posixpath.relpath(target, posixpath.join(CLASSIC, base))

    html = ATTR.sub(lambda m: m.group(1) + fix(m.group(2)) + m.group(3), html)
    html = SRCSET.sub(lambda m: m.group(1) + ", ".join(
        " ".join([fix(part.split()[0])] + part.split()[1:]) for part in m.group(2).split(",") if part.strip()
    ) + m.group(3), html)
    html = CSS_URL.sub(lambda m: m.group(1) + fix(m.group(2)) + (m.group(3) or "") + m.group(4), html)
    return html, n


def stub(page: str, target: str, title: str = "") -> str:
    """A page at `page` (a site path) that forwards to `target` (a site path), keeping query and hash."""
    href = posixpath.relpath(target, posixpath.dirname(page) or ".")
    url = SITE_URL + ("" if target == "index.html" else target)
    return STUB.format(mark=STUB_MARK, title=htmllib.escape(title or target), url=url, href=htmllib.escape(href),
                       js=repr(href))


def assemble(classic: Path, newlook: Path, out: Path) -> dict:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(newlook, out)
    root_new = set(files(newlook))
    old = files(classic)

    filled = []
    for rel in old:
        if rel in root_new or rel.startswith(NOT_FILLED):
            continue
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(classic / rel, dest)
        filled.append(rel)

    kept = {rel for rel in old if keep_in_classic(rel)}
    pointed = 0
    for rel in sorted(kept):
        dest = out / CLASSIC / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if rel.endswith(".html"):
            text = (classic / rel).read_text(encoding="utf-8", errors="surrogateescape")
            text, n = to_root(text, rel, kept)
            pointed += n
            dest.write_text(text, encoding="utf-8", errors="surrogateescape")
        else:
            shutil.copy2(classic / rel, dest)

    forwarded = []
    for rel in sorted(root_new):
        if not rel.endswith(".html"):
            continue
        target = "index.html" if rel == "docs/new-look/index.html" else rel
        page = f"{PREVIEW}/{rel}"
        (out / page).parent.mkdir(parents=True, exist_ok=True)
        (out / page).write_text(stub(page, target), encoding="utf-8")
        forwarded.append(page)

    return {"filled": filled, "classic_kept": sorted(kept), "classic_links_to_root": pointed, "forwarded": forwarded}


def diff(classic: Path, newlook: Path, out: Path) -> dict:
    """Addresses before (previous design at the root, current design under new-look/) and after."""
    old_root = set(files(classic))
    old_preview = {f"{PREVIEW}/{rel}" for rel in files(newlook)}
    after = set(files(out))
    before = old_root | old_preview
    missing = sorted(before - after)
    # The search index is rebuilt from the current design's pages: its files have hashed
    # names, so the previous index's pieces go, and the new one answers at the same pagefind/.
    index_replaced = [u for u in missing if u.startswith(NOT_FILLED)]
    root_missing = [u for u in missing if not u.startswith((PREVIEW + "/",) + NOT_FILLED)]
    preview_pages_missing = [u for u in missing if u.startswith(PREVIEW + "/") and u.endswith(".html")]
    preview_files_dropped = [u for u in missing if u.startswith(PREVIEW + "/") and not u.endswith(".html")]
    new_root = set(files(newlook))
    redesigned = sorted(u for u in old_root & new_root if u.endswith(".html"))
    added_root = sorted(u for u in after - before if not u.startswith((CLASSIC + "/", PREVIEW + "/")))
    added_classic = sorted(u for u in after - before if u.startswith(CLASSIC + "/"))
    return {"before": len(before), "after": len(after), "root_missing": root_missing, "index_replaced": index_replaced,
            "preview_pages_missing": preview_pages_missing, "preview_files_dropped": preview_files_dropped,
            "redesigned": redesigned, "added_root": added_root, "added_classic": added_classic,
            "ok": not root_missing and not preview_pages_missing}


def size(path: Path) -> int:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def report(result: dict, d: dict, total: int) -> str:
    def block(title: str, urls: list[str], limit: int | None = None) -> list[str]:
        lines = [f"### {title}: {len(urls)}", ""]
        shown = urls if limit is None else urls[:limit]
        lines += [f"- `{u}`" for u in shown]
        if limit is not None and len(urls) > limit:
            lines.append(f"- … and {len(urls) - limit} more (the full list is in the job log)")
        return lines + [""]

    exts = Counter(posixpath.splitext(u)[1] or "(none)" for u in result["filled"])
    lines = ["## Site addresses before and after", "",
             f"- **Result:** {'every address still resolves' if d['ok'] else 'SOME ADDRESSES NO LONGER RESOLVE'}",
             f"- Files before: {d['before']:,}; after: {d['after']:,}; site size: {total / 2**20:,.0f} MiB"
             + (" (over GitHub Pages' 1 GB limit)" if total > 2**30 else ""),
             f"- Root pages now in the current design (same address, new layout): {len(d['redesigned']):,}",
             f"- Files only the previous design's build makes, kept at the root: {len(result['filled']):,} ("
             + ", ".join(f"{n:,} {e}" for e, n in exts.most_common()) + ")",
             f"- Pages of the previous design under classic/: {sum(1 for u in result['classic_kept'] if u.endswith('.html')):,}"
             f" ({result['classic_links_to_root']:,} links and sources in them point to files kept once, at the root)",
             f"- Pages under new-look/ that now forward to the root: {len(result['forwarded']):,}",
             ""]
    lines += block("Root addresses that no longer resolve (must be none)", d["root_missing"])
    lines += block("new-look/ pages with no forward (must be none)", d["preview_pages_missing"])
    lines += block("Search index pieces replaced by the new index (pagefind/, hashed names)", d["index_replaced"], 10)
    lines += block("new-look/ files that aren't pages, no longer served (the catalog, scripts and search index the preview pages loaded)",
                   d["preview_files_dropped"], 50)
    lines += block("New addresses at the root", d["added_root"], 50)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--classic", type=Path, required=True, help="the previous design's finished build (_site)")
    ap.add_argument("--newlook", type=Path, required=True, help="the current design's build (_site-newlook)")
    ap.add_argument("--out", type=Path, required=True, help="where to write the site to publish")
    ap.add_argument("--report", type=Path, help="write the address report (Markdown) here")
    ap.add_argument("--list", action="store_true", help="print every changed address, not only the first 50 of each kind")
    args = ap.parse_args(argv)
    for p in (args.classic, args.newlook):
        if not (p / "index.html").exists():
            print(f"assemble: {p} has no index.html", file=sys.stderr)
            return 2
    result = assemble(args.classic, args.newlook, args.out)
    d = diff(args.classic, args.newlook, args.out)
    text = report(result, d, size(args.out))
    if args.report:
        args.report.write_text(text + "\n", encoding="utf-8")
    print(text)
    if args.list:
        for key in ("preview_files_dropped", "added_root", "redesigned"):
            print(f"\n# {key}")
            print("\n".join(d[key]))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if d["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
