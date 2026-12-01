#!/usr/bin/env python3
"""Summarize readers' page feedback for the quarterly review (site feedback, Phase 4).

The site collects nothing about its readers: no analytics, no cookies. The only feedback is
what readers choose to send through the page-feedback issue form
(.github/ISSUE_TEMPLATE/page-feedback.yml), linked from the foot of every page and from the
search page after a search. This script reads those issues and writes one Markdown report:

- by page: how many reports, how many said the page wasn't useful (No) or only partly, and
  how many are still open;
- by Common task (data/newlook/tasks.yml): the same, for the pages each task links, so a
  task whose pages draw complaints shows up as a task, not as scattered pages;
- searches: the words readers searched for when they didn't find what they needed;
- by role, where readers gave one.

The review uses it to refine the recommendations, the Common tasks and the plan's order,
rather than to add more to the home page.

    python scripts/feedback_summary.py                     # reads the issues with gh; prints the report
    python scripts/feedback_summary.py --since 2026-10-01  # only issues opened on or after a date
    python scripts/feedback_summary.py --input issues.json --output review.md

--input takes the JSON that `gh issue list --label page-feedback --state all --json
number,title,body,state,createdAt,url` prints. Standard library and PyYAML only.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REPO = "WhalerMike/modernization-workbook"
SITE = "https://whalermike.github.io/modernization-workbook/"
LABEL = "page-feedback"
TASKS = ROOT / "data/newlook/tasks.yml"
NO_RESPONSE = "_No response_"
FIELDS = {"Page": "page", "Search": "search", "Was it useful?": "useful",
          "What were you trying to do, and what was missing or wrong?": "what", "Your role (optional)": "role"}


def parse_body(body: str) -> dict[str, str]:
    """An issue form's answers, from the '### <label>' sections GitHub writes into the body."""
    out: dict[str, str] = {}
    for m in re.finditer(r"^### (.+?)\s*\n(.*?)(?=^### |\Z)", body or "", re.M | re.S):
        key = FIELDS.get(m.group(1).strip())
        value = m.group(2).strip()
        if key and value and value != NO_RESPONSE:
            out[key] = value
    return out


def page_of(url: str) -> str:
    """A feedback address as the page's source path: docs/.../x.html -> docs/.../x.md; the root is the home page."""
    url = url.split("#")[0].split("?")[0].strip()
    if not url.startswith(SITE):
        return url or "(no page)"
    rel = url[len(SITE):]
    if rel in ("", "index.html"):
        return "docs/new-look/index.md"
    return re.sub(r"\.html$", ".md", rel)


def task_pages(path: Path = TASKS) -> dict[str, list[str]]:
    """Each Common task's title and the source pages it links (data/newlook/tasks.yml)."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out: dict[str, list[str]] = {}
    for t in data.get("tasks") or []:
        pages = []
        for step in t["steps"]:
            for e in step["links"]:
                link = e["link"]
                if link.startswith(("#", "downloads/")) or "?" in link:
                    continue
                page = link.split("#")[0]
                if page not in pages:
                    pages.append(page)
        out[t["title"]] = pages
    return out


def read_issues(since: str | None) -> list[dict]:
    cmd = ["gh", "issue", "list", "-R", REPO, "--label", LABEL, "--state", "all", "--limit", "1000",
           "--json", "number,title,body,state,createdAt,url"]
    if since:
        cmd += ["--search", f"created:>={since}"]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True, encoding="utf-8").stdout)


def summarize(issues: list[dict], tasks: dict[str, list[str]], since: str | None = None) -> str:
    rows = []
    for i in issues:
        if since and i.get("createdAt", "") < since:
            continue
        a = parse_body(i.get("body", ""))
        rows.append({"n": i["number"], "url": i.get("url", ""), "open": i.get("state", "").upper() == "OPEN",
                     "page": page_of(a.get("page", "")), "search": a.get("search", ""),
                     "useful": a.get("useful", "(not given)"), "role": a.get("role", "")})

    def tally(items: list[dict]) -> str:
        c = collections.Counter(r["useful"] for r in items)
        return f"{len(items)} | {c['No']} | {c['Partly']} | {sum(1 for r in items if r['open'])}"

    lines = ["# Page feedback: quarterly summary", "",
             f"{len(rows)} report(s)" + (f" since {since}" if since else "") + ", from the page-feedback issue form. "
             "The site collects nothing else, so this is what readers chose to send, not a measure of traffic.", ""]
    if not rows:
        return "\n".join(lines + ["No feedback yet.", ""])

    lines += ["## By page", "", "| Page | Reports | Not useful | Partly | Open |", "|---|---:|---:|---:|---:|"]
    by_page = collections.defaultdict(list)
    for r in rows:
        by_page[r["page"]].append(r)
    for page, items in sorted(by_page.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        lines.append(f"| `{page}` | {tally(items)} |")

    lines += ["", "## By Common task", "",
              "A report counts toward every task that links its page.", "",
              "| Task | Reports | Not useful | Partly | Open |", "|---|---:|---:|---:|---:|"]
    for title, pages in tasks.items():
        items = [r for r in rows if r["page"] in pages]
        if items:
            lines.append(f"| {title} | {tally(items)} |")

    searches = [r for r in rows if r["search"]]
    lines += ["", "## Searches that didn't find what readers needed", ""]
    if searches:
        lines += ["| Searched for | Reports | Issues |", "|---|---:|---|"]
        by_q = collections.defaultdict(list)
        for r in searches:
            by_q[r["search"].strip().lower()].append(r)
        for q, items in sorted(by_q.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            lines.append(f"| {q} | {len(items)} | " + ", ".join(f"#{r['n']}" for r in items) + " |")
    else:
        lines.append("None.")

    roles = collections.Counter(r["role"] for r in rows if r["role"])
    lines += ["", "## By role", ""]
    lines += [f"- {role}: {n}" for role, n in roles.most_common()] or ["No reader gave a role."]
    return "\n".join(lines + [""])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--input", help="the JSON gh issue list prints (default: read the issues with gh)")
    ap.add_argument("--since", help="only issues opened on or after this date (YYYY-MM-DD)")
    ap.add_argument("--output", help="write the report here (default: print it)")
    args = ap.parse_args(argv)
    issues = json.loads(Path(args.input).read_text(encoding="utf-8")) if args.input else read_issues(args.since)
    report = summarize(issues, task_pages(), args.since)
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8", newline="\n")
        print(f"Wrote {args.output}")
    else:
        sys.stdout.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
