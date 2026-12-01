#!/usr/bin/env python3
"""Put the site together for GitHub Pages, and check that no address breaks.

The deploy workflow (.github/workflows/quarto-pages.yml) builds, in parallel:

- the site (scripts/newlook/render.py, _site-newlook/): every page, the exports
  for AI tools beside them (scripts/build_ai_exports.py) and the search index;
- the downloads (_downloads/): each page's Word file, the Word editions and
  chapter files (scripts/build_bundles.py) and every kit zip, at the paths the
  site serves them from.

This script writes the site to publish (--out):

1. The site at the root.
2. The downloads at the same paths. Where both builds have a file, the site's
   copy is kept and the report counts it.
3. Forwarding pages for the two earlier layouts, so their addresses keep
   working: under new-look/ (where the design was previewed) and under classic/
   (where the previous design was published briefly before it was
   archived), a page at every address the root serves as a page, and at every
   page address under those folders in the baseline, that forwards to the same
   page at the root.

Then it checks every address in the baseline (--baseline, data/site-addresses.txt:
every file the site served when the list was last refreshed) against the site
to publish, and exits 1 if one no longer resolves. Three kinds of baseline address
may go, and the report lists them:

- pieces of the search index (pagefind/ below its top folder): their names are
  hashes of the content, so each build replaces them, and the index answers at
  the same pagefind/pagefind.js;
- Quarto's hashed style files (site_libs/.../bootstrap-<hash>.min.css and the
  like): a style change renames them, and every page links the new name. One
  goes only if the site has the same file under a new hash;
- files under classic/ and new-look/ that aren't pages (styles, scripts, data
  files and search index the old layouts' pages loaded): those pages now forward,
  so nothing loads them.

A forwarding page whose target the site doesn't have also fails the check.

    python scripts/newlook/assemble.py --site _site-newlook --downloads _downloads --out _site-pages \\
        --baseline data/site-addresses.txt --report url-diff.md --addresses site-addresses.txt
    python scripts/newlook/assemble.py ... --write-baseline   # refresh the baseline on purpose

Refresh the baseline only when addresses are meant to go (and then add each old
page to scripts/redirects.yml instead, where it can be). The deploy's url-diff
artifact holds site-addresses.txt, the list for the site it published, in the
same format: copying it over data/site-addresses.txt is the same refresh.
"""

from __future__ import annotations

import argparse
import html as htmllib
import os
import posixpath
import re
import shutil
import sys
from pathlib import Path

SITE_URL = "https://whalermike.github.io/modernization-workbook/"
# Earlier layouts whose pages forward to the same page at the root.
FORWARDED = ("new-look", "classic")
PAGEFIND = "pagefind/"
HASHED_META = re.compile(r"pagefind\.[^/]+_[0-9a-f]+\.pf_meta")
# Quarto names some site_libs files after a hash of their content (bootstrap-<32 hex>.min.css).
HASHED_LIB = re.compile(r"(?:^|.*/)site_libs/(.+)-[0-9a-f]{32}(\.[a-z.]+)")
FORWARD = re.compile(r'http-equiv="refresh" content="0; url=([^"]+)"')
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
BASELINE_HEAD = """# Every address the site serves, one site path a line (scripts/newlook/assemble.py).
# The deploy fails if one of them no longer resolves. Refresh it on purpose only:
# python scripts/newlook/assemble.py ... --write-baseline, or copy site-addresses.txt
# from a deploy's url-diff artifact. Search index pieces (pagefind/*/) and Quarto's
# hashed site_libs files aren't listed.
"""


def files(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


def forwarded(rel: str) -> str | None:
    """The folder of an earlier layout a path is under, or None."""
    top = rel.split("/", 1)[0]
    return top if top in FORWARDED and "/" in rel else None


def index_piece(rel: str) -> bool:
    """A piece of a search index: hashed names below pagefind/, replaced by every build."""
    i = rel.find(PAGEFIND)
    if i < 0 or (i > 0 and rel[i - 1] != "/"):
        return False
    rest = rel[i + len(PAGEFIND):]
    # Below the top folder, or a hashed file at its top (pagefind.en_<hash>.pf_meta).
    return "/" in rest or HASHED_META.fullmatch(rest) is not None


def hashed_lib(rel: str) -> str | None:
    """For a Quarto site_libs file named after its content hash, the name without the hash; else None."""
    m = HASHED_LIB.fullmatch(rel)
    return rel[:m.start(1)] + m.group(1) + m.group(2) if m else None


def listed(rel: str) -> bool:
    """Whether an address goes in the baseline."""
    return not index_piece(rel) and hashed_lib(rel) is None


def stub(page: str, target: str, title: str = "") -> str:
    """A page at `page` (a site path) that forwards to `target` (a site path), keeping query and hash."""
    href = posixpath.relpath(target, posixpath.dirname(page) or ".")
    url = SITE_URL + ("" if target == "index.html" else target)
    return STUB.format(mark=STUB_MARK, title=htmllib.escape(title or target), url=url, href=htmllib.escape(href),
                       js=repr(href))


def forward_target(page: str) -> str:
    """The root page a forwarded page goes to."""
    rel = page.split("/", 1)[1]
    return "index.html" if rel == "docs/new-look/index.html" else rel


def read_baseline(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def write_baseline(path: Path, addresses: list[str]) -> None:
    path.write_text(BASELINE_HEAD + "".join(a + "\n" for a in sorted(addresses) if listed(a)),
                    encoding="utf-8", newline="\n")


def assemble(site: Path, downloads: Path | None, out: Path, baseline: list[str] = ()) -> dict:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(site, out)
    have = set(files(site))

    added, both = [], []
    if downloads is not None:
        for rel in files(downloads):
            if rel in have:
                both.append(rel)
                continue
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(downloads / rel, dest)
            added.append(rel)
            have.add(rel)

    pages = {rel for rel in have if rel.endswith(".html") and not forwarded(rel)}
    stubs = set()
    for prefix in FORWARDED:
        stubs |= {f"{prefix}/{rel}" for rel in pages}
    stubs |= {rel for rel in baseline if rel.endswith(".html") and forwarded(rel)}
    for page in sorted(stubs - have):
        (out / page).parent.mkdir(parents=True, exist_ok=True)
        (out / page).write_text(stub(page, forward_target(page)), encoding="utf-8")
    return {"downloads": added, "in_both": both, "forwarded": sorted(stubs - have)}


def check(baseline: list[str], out: Path) -> dict:
    """Every baseline address against the site to publish."""
    after = set(files(out))
    missing = [u for u in baseline if u not in after]
    index_replaced = [u for u in missing if index_piece(u)]
    support_dropped = [u for u in missing if forwarded(u) and not u.endswith(".html") and not index_piece(u)]
    # A hashed style file may go when the site has the same file under a new hash.
    renamed = {hashed_lib(u) for u in after} - {None}
    lib_replaced = [u for u in missing if u not in support_dropped and hashed_lib(u) in renamed]
    lost = [u for u in missing if u not in set(index_replaced) | set(support_dropped) | set(lib_replaced)]
    # Forwarding pages (ours, and scripts/write_redirects.py's) must land on a file the site has.
    dangling = []
    for rel in sorted(after):
        if not rel.endswith(".html"):
            continue
        with open(out / rel, encoding="utf-8", errors="replace") as f:
            head = f.read(2048)
        m = FORWARD.search(head)
        if not m:
            continue
        target = htmllib.unescape(m.group(1)).split("#", 1)[0].split("?", 1)[0]
        if target.startswith(SITE_URL):
            resolved = target[len(SITE_URL):] or "."
        elif not target or re.match(r"^[a-z][a-z0-9+.-]*:|^/", target, re.I):
            continue
        else:
            resolved = posixpath.join(posixpath.dirname(rel), target)
        if resolved.endswith("/") or resolved in (".", ""):
            resolved = posixpath.join(resolved, "index.html")
        resolved = posixpath.normpath(resolved)
        if resolved not in after:
            dangling.append(f"{rel} -> {resolved}")
    if index_replaced and PAGEFIND + "pagefind.js" not in after:
        lost += [PAGEFIND + "pagefind.js (the search index)"]
    new = sorted(u for u in after - set(baseline) if listed(u) and not forwarded(u))
    return {"baseline": len(baseline), "after": len(after), "lost": lost, "dangling": dangling,
            "index_replaced": index_replaced, "lib_replaced": lib_replaced, "support_dropped": support_dropped,
            "new": new,
            "ok": not lost and not dangling}


def size(path: Path) -> int:
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def report(result: dict, d: dict, total: int, baseline_name: str) -> str:
    def block(title: str, urls: list[str], limit: int | None = None) -> list[str]:
        lines = [f"### {title}: {len(urls)}", ""]
        shown = urls if limit is None else urls[:limit]
        lines += [f"- `{u}`" for u in shown]
        if limit is not None and len(urls) > limit:
            lines.append(f"- … and {len(urls) - limit} more (the full list is in the job log)")
        return lines + [""]

    lines = ["## Site addresses", "",
             f"- **Result:** {'every baseline address still resolves' if d['ok'] else 'SOME ADDRESSES NO LONGER RESOLVE'}",
             f"- Baseline ({baseline_name}): {d['baseline']:,} addresses; site to publish: {d['after']:,} files; "
             f"size: {total / 2**20:,.0f} MiB" + (" (over GitHub Pages' 1 GB limit)" if total > 2**30 else ""),
             f"- Downloads added at the root (Word files, Word editions, kit zips): {len(result['downloads']):,}"
             + (f"; {len(result['in_both']):,} also built by the site, which kept its own" if result["in_both"] else ""),
             f"- Forwarding pages under {' and '.join(p + '/' for p in FORWARDED)}: {len(result['forwarded']):,}",
             ""]
    lines += block("Baseline addresses that no longer resolve (must be none)", d["lost"])
    lines += block("Forwarding pages whose target is missing (must be none)", d["dangling"])
    lines += block("Files in both builds (the site's copy kept)", result["in_both"], 50)
    lines += block("Search index pieces replaced by the new index (pagefind/, hashed names)", d["index_replaced"], 10)
    lines += block("Hashed style files replaced under a new hash (site_libs/)", d["lib_replaced"], 10)
    lines += block("Files under classic/ and new-look/ that aren't pages, no longer served (their pages forward)",
                   d["support_dropped"], 20)
    lines += block("New addresses (not in the baseline)", d["new"], 50)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--site", type=Path, required=True, help="the site's build (_site-newlook)")
    ap.add_argument("--downloads", type=Path, help="the downloads build (_downloads)")
    ap.add_argument("--out", type=Path, required=True, help="where to write the site to publish")
    ap.add_argument("--baseline", type=Path, required=True, help="the address list to check (data/site-addresses.txt)")
    ap.add_argument("--report", type=Path, help="write the address report (Markdown) here")
    ap.add_argument("--addresses", type=Path, help="write the published site's address list here (baseline format)")
    ap.add_argument("--write-baseline", action="store_true",
                    help="after a successful check, rewrite --baseline with the published site's addresses")
    ap.add_argument("--list", action="store_true", help="print every new address, not only the first 50")
    args = ap.parse_args(argv)
    if not (args.site / "index.html").exists():
        print(f"assemble: {args.site} has no index.html", file=sys.stderr)
        return 2
    if args.downloads is not None and not args.downloads.is_dir():
        print(f"assemble: {args.downloads} doesn't exist", file=sys.stderr)
        return 2
    baseline = read_baseline(args.baseline) if args.baseline.is_file() else []
    if not baseline and not args.write_baseline:
        print(f"assemble: {args.baseline} is missing or empty; nothing to check against", file=sys.stderr)
        return 2
    result = assemble(args.site, args.downloads, args.out, baseline)
    d = check(baseline, args.out)
    text = report(result, d, size(args.out), args.baseline.as_posix())
    if args.report:
        args.report.write_text(text + "\n", encoding="utf-8")
    print(text)
    after = files(args.out)
    if args.addresses:
        write_baseline(args.addresses, after)
    if args.list:
        print("\n# new\n" + "\n".join(d["new"]))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    if args.write_baseline:
        if d["dangling"]:
            print("assemble: not refreshing the baseline while a forwarding page has no target", file=sys.stderr)
            return 1
        write_baseline(args.baseline, after)
        print(f"Wrote {args.baseline} ({sum(1 for a in after if listed(a)):,} addresses)"
              + (f"; {len(d['lost'])} address(es) dropped from it, listed above" if d["lost"] else ""))
        return 0
    return 0 if d["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
