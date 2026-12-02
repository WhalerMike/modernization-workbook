#!/usr/bin/env python3
"""Post-render step for the site's build (scripts/newlook/render.py).

- Publishes the home page at the site root. The home page's source is
  docs/new-look/index.md (index.qmd is the archived design's home and isn't
  rendered), so its rendered page is copied to index.html with every
  relative link and source rebased from docs/new-look/ to the root.
- Turns docs/new-look/index.html into a page that forwards to the root, so the
  old address keeps working, and points links to it at the root instead.
- Writes docs/new-look/browse.html, the catalog's old page, as a page that forwards
  to the catalog on the home page (index.html#browse), keeping the address's
  filters (?type=Book&role=…), so shared filtered addresses keep working. It's
  written here, not in scripts/redirects.yml, because those forwarding pages drop
  the query and are written before the home page exists at the root.
- Puts the root, not docs/new-look/index.html, in sitemap.xml.

Links to files this build doesn't produce (the Word editions, kit zips and other
downloads, which the deploy workflow's downloads job builds beside this
render) stay relative: scripts/newlook/assemble.py puts those files
at the same paths at the site root, so the links resolve there.

Runs as a Quarto post-render script; by hand: python scripts/newlook/postrender.py [--out _site-newlook]
"""

from __future__ import annotations

import argparse
import os
import posixpath
import re
import sys
from pathlib import Path

SITE_URL = "https://whalermike.github.io/modernization-workbook/"
HOME_SRC = "docs/new-look/index.html"
# Marks the forwarding page this script writes, so a later run doesn't publish it as the home page.
STUB_MARK = "<!-- newlook postrender: forwards to the site root -->"
ATTR = re.compile(r'(\s(?:href|src|action|poster|data-src)=")([^"#?:]*)((?:[?#][^"]*)?")')
OFFSET = re.compile(r'(<meta name="quarto:offset" content=")([^"]*)(")')

STUB = """<!DOCTYPE html>
{mark}
<html lang="en"><head><meta charset="utf-8">
<title>Federal Modernization Workbook</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={home}">
<script>window.location.replace({home!r} + window.location.search + window.location.hash);</script>
</head><body><p>The home page is at <a href="{home}">{url}</a>.</p></body></html>
"""
# Old pages that now live on the home page: page -> the home page's anchor for them.
HOME_FORWARDS = {"docs/new-look/browse.html": "browse"}
FORWARD_STUB = """<!DOCTYPE html>
{mark}
<html lang="en"><head><meta charset="utf-8">
<title>Federal Modernization Workbook</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={home}#{anchor}">
<script>window.location.replace({home!r} + window.location.search + (window.location.hash || {hash!r}));</script>
</head><body><p>This page is now part of the home page: <a href="{home}#{anchor}">{url}</a>.</p></body></html>
"""


def rebase(html: str, src_dir: str, dst_dir: str = "") -> str:
    """Rewrite a page's relative links and sources as seen from dst_dir instead of src_dir."""

    def sub(m: re.Match) -> str:
        url = m.group(2)
        if not url or url.startswith(("/", "data:", "mailto:", "javascript:")):
            return m.group(0)
        target = posixpath.normpath(posixpath.join(src_dir, url))
        if target.startswith(".."):
            return m.group(0)
        new = posixpath.relpath(target, dst_dir or ".")
        if url.endswith("/") and not new.endswith("/"):
            new += "/"
        return m.group(1) + new + m.group(3)

    html = ATTR.sub(sub, html)
    depth = len([p for p in dst_dir.split("/") if p])
    return OFFSET.sub(lambda m: m.group(1) + ("../" * depth or "./") + m.group(3), html)


def retarget_home(html: str, page: str) -> str:
    """Point a page's links to docs/new-look/index.html at the site root's index.html."""
    base = posixpath.dirname(page)

    def sub(m: re.Match) -> str:
        url = m.group(2)
        if not url or url.startswith(("/", "data:", "mailto:")):
            return m.group(0)
        if posixpath.normpath(posixpath.join(base, url)) != HOME_SRC:
            return m.group(0)
        return m.group(1) + posixpath.relpath("index.html", base or ".") + m.group(3)

    return ATTR.sub(sub, html)


def publish_home(out: Path) -> bool:
    """Copy the rendered home page to index.html and leave a forwarding page in its place."""
    src = out / HOME_SRC
    if not src.exists():
        return False
    text = src.read_text(encoding="utf-8")
    if STUB_MARK in text:
        return False
    home = rebase(retarget_home(text, HOME_SRC), posixpath.dirname(HOME_SRC))
    home = home.replace(SITE_URL + HOME_SRC, SITE_URL)
    (out / "index.html").write_text(home, encoding="utf-8")
    src.write_text(STUB.format(mark=STUB_MARK, url=SITE_URL, home="../../index.html"), encoding="utf-8")
    return True


def forward_to_home(out: Path) -> list[str]:
    """Write each old page in HOME_FORWARDS as a page that forwards to its place on the home page."""
    if not (out / "index.html").exists():
        return []
    done = []
    for page, anchor in HOME_FORWARDS.items():
        home = posixpath.relpath("index.html", posixpath.dirname(page) or ".")
        text = FORWARD_STUB.format(mark=STUB_MARK, url=SITE_URL + "#" + anchor, home=home, anchor=anchor,
                                   hash="#" + anchor)
        f = out / page
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
            done.append(page)
    return done


def fix_sitemap(out: Path) -> bool:
    f = out / "sitemap.xml"
    if not f.exists():
        return False
    text = f.read_text(encoding="utf-8")
    new = text.replace(f"<loc>{SITE_URL}{HOME_SRC}</loc>", f"<loc>{SITE_URL}</loc>")
    # Forwarding pages aren't pages to index.
    for page in HOME_FORWARDS:
        new = re.sub(rf"\s*<url>\s*<loc>{re.escape(SITE_URL + page)}</loc>.*?</url>", "", new, flags=re.S)
    if new != text:
        f.write_text(new, encoding="utf-8")
    return new != text


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--out", help="the build's output folder (default: Quarto's, else _site-newlook)")
    args = ap.parse_args(argv)
    out = Path(args.out or os.environ.get("QUARTO_PROJECT_OUTPUT_DIR") or "_site-newlook")
    if not out.is_dir():
        print(f"newlook postrender: {out} not found", file=sys.stderr)
        return 1
    listed = os.environ.get("QUARTO_PROJECT_OUTPUT_FILES")
    files = [Path(f) for f in listed.splitlines() if f.endswith(".html")] if listed else list(out.rglob("*.html"))
    changed = 0
    for f in files:
        f = f if f.is_absolute() or f.exists() else out / f
        if not f.exists():
            continue
        page = f.resolve().relative_to(out.resolve()).as_posix()
        if page in (HOME_SRC, "index.html") or page in HOME_FORWARDS:
            continue
        text = f.read_text(encoding="utf-8")
        new = retarget_home(text, page)
        if new != text:
            f.write_text(new, encoding="utf-8")
            changed += 1
    home = publish_home(out)
    forwards = forward_to_home(out)
    sitemap = fix_sitemap(out)
    print(f"newlook postrender: home page {'published at index.html' if home else 'unchanged'}; "
          f"{len(forwards)} old page(s) forwarding to it written; "
          f"links to it pointed at the root in {changed} page(s); sitemap {'updated' if sitemap else 'unchanged'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
