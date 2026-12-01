#!/usr/bin/env python3
"""Build what the New Look adds to each page, and its generated pages.

Runs as a pre-render step of the New Look build only (newlook/_quarto-newlook.yml,
scripts/newlook/render.py). It reads the pages' own front matter, folder order and
links, docs/presentations/videos.json, docs/training/labs.md, the catalog
(scripts/build_catalog.py) and the hand-kept files in data/newlook/, and writes:

- _newlook/context/<page>.json for every published page (git-ignored, build
  only). newlook/newlook.lua reads it and adds, on that page:
    1. the content-type label above the title (data/newlook/doc-types.yml);
    2. the "Applies to" line (data/newlook/applies-to.yml);
    3. a #gcc-availability anchor on the page's GCC availability section;
    5. Microsoft Learn training cards (data/newlook/learn-training.yml);
    6. Pagefind filters: type, scope (the search page's tabs), book, audience;
    7. "At a glance" on learning paths, "Module N of M" on modules and chapters;
    4. a Related block at the end: next page, matching module or chapter, lab,
       video, guide step and Microsoft Learn (data/newlook/related.yml adds more);
    8. Overview / Build / Train / Labs / Watch / Reference cards on book landing
       pages and guides;
    9. portal-or-code tabs where data/newlook/tabs.yml supplies the portal side.
  It also carries the page's status label (scripts/page_status.py), which
  assets/research-banner.lua shows above the title and, when the reader should
  take care, in a callout at the top of the page.
- docs/new-look/gcc-availability.md: every page's GCC availability section.
- The home page's parts (docs/new-look/index.md includes them): _topics.md, the topic
  hubs by group (data/topics.yml and the Topics menu in _quarto.yml); _roles.md, the
  roles and their reading plans; _paths.md, the featured learning paths; _more.md, the
  catalog counts and the classic home's buttons; _checked.md, the classic home's
  "Built to be checked" band. The home's title and subtitle are the classic home's
  headline and pitch (index.qmd), so the two homes say the same thing.
- docs/new-look/plans/*.md: reading plans by role (data/newlook/reading-plans.yml).
- docs/new-look/tasks.md: ways in by intent and six common tasks, each a sequence of
  existing pages (data/newlook/tasks.yml). A page in a task's sequence gets a "Next in
  this task" row in its Related block.
- docs/new-look/findings.md: where each assessment finding gets fixed, from the Start Kit's
  routes and the Zero Trust Assessment kit's finding families.
  Those pages are committed; `--check` fails if they're out of date.

    python scripts/newlook/build_context.py           # write both
    python scripts/newlook/build_context.py --check   # exit 1 if the committed pages are stale
"""

from __future__ import annotations

import argparse
import html
import json
import os
import posixpath
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_catalog  # noqa: E402
import page_status  # noqa: E402

ROOT = Path(os.environ.get("QUARTO_PROJECT_DIR") or Path(__file__).resolve().parents[2])
CONTEXT = Path("_newlook/context")
GCC_PAGE = Path("docs/new-look/gcc-availability.md")
PLANS_DIR = Path("docs/new-look/plans")
TASKS_PAGE = Path("docs/new-look/tasks.md")
FINDINGS_PAGE = Path("docs/new-look/findings.md")
START_KIT_ROUTES = Path("examples/start-kit/config/finding-routes.json")
START_KIT_RULES = Path("examples/start-kit/powershell/FMPResultAssessment/FMPResultAssessment.psm1")
ZTA_FAMILIES = Path("examples/zta-results/config/finding-families.json")
REPO_BLOB = "https://github.com/WhalerMike/modernization-workbook/blob/main/"
# Phase 4 of the site feedback: every page asks for feedback through a GitHub issue form
# (.github/ISSUE_TEMPLATE/page-feedback.yml). The site collects nothing else.
SITE = "https://whalermike.github.io/modernization-workbook/"
FEEDBACK_FORM = "https://github.com/WhalerMike/modernization-workbook/issues/new"
ADDRESSES = Path("data/site-addresses.txt")
# The home page's generated parts (docs/new-look/index.md includes them): the topic
# hubs by group, "Start with these" (_start.md), the roles, the featured learning paths, the catalog counts with the
# classic home's buttons, and the classic home's "Built to be checked" band. The home's
# title and subtitle are the classic home's headline and pitch (index.qmd), so the two
# homes never disagree.
START_INCLUDE = Path("docs/new-look/_start.md")
TOPICS_INCLUDE = Path("docs/new-look/_topics.md")
ROLES_INCLUDE = Path("docs/new-look/_roles.md")
PATHS_INCLUDE = Path("docs/new-look/_paths.md")
MORE_INCLUDE = Path("docs/new-look/_more.md")
CHECKED_INCLUDE = Path("docs/new-look/_checked.md")
# The classic home's buttons the home page keeps, by their text.
INTRO_BUTTONS = ("Start here: 7-minute briefing", "Start Kit scripts (.zip)", "Help Desk Kit (.zip)")
GCC_ALIAS = "gcc-availability"
# Folders and pages the New Look publishes (the current site's render list).
PAGE_GLOBS = ["docs/start-here.md", "docs/downloads.md", "docs/books/**/*.md", "docs/presentations/**/*.md",
              "docs/inspiration/**/*.md", "docs/about/**/*.md", "docs/reference/**/*.md", "docs/training/**/*.md",
              "docs/evaluations/**/*.md", "docs/research/index.md", "docs/project-plans/**/*.md",
              "docs/new-look/**/*.md", "workbook-map.qmd"]
GCC_HEADING = re.compile(r"\bGCC\b|government[- ]clouds?|commercial availability|availability in commercial", re.I)
HEADING = re.compile(r"^(#{2,3}) (.+?)\s*(?:\{([^}]*)\})?\s*$", re.M)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
GENERATED = "<!-- Generated by scripts/newlook/build_context.py. Edit its data files, not this page. -->"


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def html_of(rel: str) -> str:
    return re.sub(r"\.(md|qmd)$", ".html", rel)


def href(from_rel: str, to: str, ext: str = ".html") -> str:
    """A link from one page to another page (a source path, with an optional #anchor or ?query)."""
    if to.startswith("http"):
        return to
    m = re.match(r"([^#?]*)(.*)", to)
    target, rest = m.group(1), m.group(2)
    if ext == ".html":
        target = html_of(target)
    return posixpath.relpath(target, posixpath.dirname(from_rel) or ".") + rest


def auto_id(text: str) -> str:
    """Pandoc's identifier for a heading without one."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_]", "", text).lower()
    text = re.sub(r"[^\w\s.-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return re.sub(r"^[^a-z]+", "", text)


def duration(minutes: int | None) -> str:
    if not minutes:
        return ""
    h, m = divmod(int(minutes), 60)
    return f"{h} hr {m} min" if h and m else (f"{h} hr" if h else f"{m} min")


class Site:
    def __init__(self, root: Path = ROOT) -> None:
        self.root = root
        self.data = {name: yaml.safe_load((root / "data/newlook" / f"{name}.yml").read_text(encoding="utf-8")) or {}
                     for name in ("doc-types", "applies-to", "learn-training", "reading-plans", "tabs", "related",
                                  "tasks")
                     if (root / "data/newlook" / f"{name}.yml").exists()}
        self.catalog = build_catalog.Builder(root).build()
        self.items = {it["id"]: it for it in self.catalog["items"]}
        self.pages = self._pages()
        self.meta: dict[str, dict] = {}
        self.body: dict[str, str] = {}
        for p in self.pages:
            m, b = build_catalog.read(root / p)
            self.meta[p], self.body[p] = m, b
        self.videos = self._videos()
        self.labs = self._labs()
        self.books = {int(m.group(1)): p for p in self.pages
                      if (m := re.fullmatch(r"docs/books/b(\d\d)-[^/]+/index\.md", p))}
        self.editions = self._editions()
        self.statuses = page_status.Statuses(root)

    # ------------------------------------------------------------ inputs

    def _pages(self) -> list[str]:
        out = set()
        for g in PAGE_GLOBS:
            for p in self.root.glob(g):
                rel = p.relative_to(self.root).as_posix()
                if not any(part.startswith("_") for part in rel.split("/")):
                    out.add(rel)
        return sorted(out)

    def _videos(self) -> dict[str, list[dict]]:
        manifest = self.root / "docs/presentations/videos.json"
        out: dict[str, list[dict]] = {}
        if manifest.exists():
            for v in json.loads(manifest.read_text(encoding="utf-8")):
                src = v.get("source") or str(v.get("page") or "").replace(".html", ".md")
                out.setdefault(src, []).append(v)
        return out

    def _labs(self) -> dict[str, dict]:
        """Page -> {"pages": [related chapter or module pages], "labs": [(text, target)]}, from labs.md rows."""
        page = self.root / "docs/training/labs.md"
        out: dict[str, dict] = {}
        if not page.exists():
            return out
        for line in page.read_text(encoding="utf-8").splitlines():
            if not line.startswith("| ["):
                continue
            links = [(t, posixpath.normpath(posixpath.join("docs/training", u))) for t, u in LINK.findall(line)
                     if not u.startswith("http")]
            pages = sorted({u.split("#")[0] for t, u in links if not t.startswith("Lab") and t != "commands"})
            labs = [(t, u) for t, u in links if t.startswith("Lab ")]
            for p in pages:
                entry = out.setdefault(p, {"pages": [], "labs": []})
                entry["pages"] += [q for q in pages if q != p and q not in entry["pages"]]
                entry["labs"] += [l for l in labs if l[1].split("#")[0] == p and l not in entry["labs"]]
            # A module's labs live on the chapter it runs: give the module the chapter's labs too.
            for p in pages:
                for q in pages:
                    if q != p:
                        out[p]["labs"] += [l for l in out.get(q, {}).get("labs", []) if l not in out[p]["labs"]]
        return out

    def _editions(self) -> dict[str, str]:
        cfg = yaml.safe_load((self.root / "scripts/bundles.yml").read_text(encoding="utf-8")) or {}
        out = {}
        for b in cfg.get("bundles") or []:
            root = str(b.get("root") or "")
            pages = b.get("pages") or []
            if re.fullmatch(r"docs/books/b\d\d-[^/]+", root):
                out.setdefault(root + "/index.md", b["output"])
            elif root == "docs/books/guides" and len(pages) == 1 and "*" not in pages[0]:
                out.setdefault(f"{root}/{pages[0]}", b["output"])
        return out

    # ------------------------------------------------------------ facts per page

    def title(self, p: str) -> str:
        t = str(self.meta.get(p, {}).get("title") or "")
        if not t and p in self.items:
            t = self.items[p]["title"]
        return re.sub(r"\s+", " ", t).strip() or Path(p).stem

    def label(self, p: str) -> str:
        cfg = self.data.get("doc-types", {})
        for rx, label in cfg.get("rules", []):
            if re.search(rx, p):
                return label
        dt = str(self.meta.get(p, {}).get("doc-type") or "")
        return (cfg.get("doc-types") or {}).get(dt) or cfg.get("fallback", "Page")

    def scope(self, label: str) -> str:
        for scope, labels in (self.data.get("doc-types", {}).get("scopes") or {}).items():
            if label in labels:
                return scope
        return "Reference"

    def applies(self, p: str) -> str:
        cfg = self.data.get("applies-to", {})
        best, text = "", cfg.get("default", "")
        for prefix, value in (cfg.get("prefixes") or {}).items():
            if p.startswith(prefix) and len(prefix) > len(best):
                best, text = prefix, value
        return text or ""

    def owner(self, p: str) -> dict | None:
        """The catalog item a page belongs to: its path, workbook, book or guide."""
        if p in self.items:
            return self.items[p]
        if re.match(r"docs/training/ms-automation-", p):
            return self.items.get("path:ms-automation")
        m = re.match(r"(docs/training/[^/]+|docs/project-plans/developer-workbooks/[^/]+|docs/books/b\d\d-[^/]+)/", p)
        if m:
            return self.items.get(m.group(1) + "/index.md")
        return None

    def book_numbers(self, p: str) -> list[int]:
        m = re.match(r"docs/books/b(\d\d)-", p)
        if m:
            return [int(m.group(1))]
        owner = self.owner(p)
        src = owner["id"] if owner and not owner["id"].startswith("path:") else p
        rb = str((self.meta.get(src) or self.meta.get(p) or {}).get("research-book") or "")
        return [int(n) for n in re.findall(r"\d+", rb)]

    def siblings(self, p: str) -> list[str]:
        """The numbered pages of p's folder (or its module series), in order."""
        if re.match(r"docs/training/ms-automation-", p):
            return sorted((q for q in self.pages if q.startswith("docs/training/ms-automation-")),
                          key=lambda q: int(self.meta[q].get("series-order") or 0))
        folder = posixpath.dirname(p)
        return [q for q in self.pages if posixpath.dirname(q) == folder
                and re.match(r"r?\d\d-", posixpath.basename(q))]

    def gcc_sections(self, p: str) -> list[tuple[int, str, str]]:
        """(level, heading text, id) of each GCC availability heading on the page."""
        out = []
        body = re.sub(r"^```.*?^```", "", self.body.get(p, ""), flags=re.M | re.S)
        for m in HEADING.finditer(body):
            text, attrs = m.group(2), m.group(3) or ""
            if not GCC_HEADING.search(text):
                continue
            ident = re.search(r"#([\w.-]+)", attrs)
            out.append((len(m.group(1)), text, ident.group(1) if ident else auto_id(text)))
        return out

    def learn_cards(self, p: str, limit: int = 3) -> list[dict]:
        cfg = self.data.get("learn-training", {})
        owner = self.owner(p)
        # The keyword subjects (data/catalog-overrides.yml), which learn-training.yml is keyed by.
        topics = owner.get("subjects", []) if owner else []
        cards: list[dict] = []
        for prefix, extra in (cfg.get("pages") or {}).items():
            if p.startswith(prefix):
                cards += extra
        for t in topics:
            cards += (cfg.get("topics") or {}).get(t, [])
        seen, out = set(), []
        for c in cards:
            if c["uid"] not in seen:
                seen.add(c["uid"])
                out.append(c)
        return out[:limit]

    # ------------------------------------------------------------ HTML blocks

    def pagefind(self, p: str, label: str) -> str:
        books = self.book_numbers(p)
        values = [("type", label), ("scope", self.scope(label))]
        values += [("book", f"Book {n:02d}") for n in books]
        values += [("audience", str(a)) for a in (self.meta[p].get("audience") or [])]
        spans = "".join(f'<span data-pagefind-filter="{esc(k)}">{esc(v)}</span>' for k, v in values)
        return f'<div class="nl-pf" hidden data-pagefind-ignore>{spans}</div>'

    def position(self, p: str) -> str:
        sib = self.siblings(p)
        if p not in sib:
            return ""
        owner = self.owner(p)
        if not owner:
            return ""
        unit = "Module" if owner["type"] == "Learning path" else "Chapter"
        numbered = [q for q in sib if not posixpath.basename(q).startswith("r")]
        if p not in numbered:
            return ""
        n = numbered.index(p) + 1
        url = owner["url"].replace(".html", ".md") if not owner["id"].startswith("path:") else owner["url"]
        name = re.sub(r"^Learning path:\s*", "", owner["title"])
        return (f'<p class="nl-position"><span class="nl-position-n">{unit} {n} of {len(numbered)}</span> · '
                f'Part of <a href="{esc(href(p, url))}">{esc(name)}</a></p>')

    def glance(self, p: str) -> str:
        it = self.items.get(p)
        if not it or it["type"] != "Learning path":
            return ""
        body = self.body.get(p, "")
        rows = [("Level", it["level"] if it["level"] != "Unrated" else "")]
        rows.append(("Roles", ", ".join(build_catalog.path_roles(body)) or ", ".join(it["roles"])))
        rows.append(("Products", build_catalog.stated(body, "Products?") or build_catalog.stated(body, "Product")))
        rows.append(("Modules", str(it["count"] or "")))
        rows.append(("Time", (("about " if it["reading_source"] == "estimate" else "") + duration(it["reading_minutes"])) if it["reading_minutes"] else ""))
        rows.append(("Video", duration(it["video_minutes"])))
        lab = next((x for x in self.catalog["items"] if x["type"] == "Lab set" and x.get("family") == it.get("family")), None)
        if lab:
            rows.append(("Labs", f'<a href="{esc(href(p, lab["id"]))}">{lab["count"]} labs</a>'))
        rows.append(("Status", it["status"] if it["status"] != "Not tracked" else ""))
        dl = "".join(f"<div><dt>{esc(k)}</dt><dd>{v if k == 'Labs' else esc(v)}</dd></div>" for k, v in rows if v)
        return f'<section class="nl-glance" aria-label="At a glance"><p class="nl-glance-title">At a glance</p><dl>{dl}</dl></section>'

    def learn(self, p: str) -> str:
        cards = self.learn_cards(p)
        if not cards:
            return ""
        lis = []
        for c in cards:
            meta = " · ".join(x for x in (duration(c.get("minutes")), c.get("level", "")) if x)
            lis.append(f'<li class="nl-learn-card"><span class="nl-learn-kind">{esc(c["kind"])}</span>'
                       f'<a href="{esc(c["url"])}">{esc(c["title"])}</a>'
                       + (f'<span class="nl-learn-meta">{esc(meta)}</span>' if meta else "") + "</li>")
        return ('<section class="nl-learn" aria-label="Microsoft Learn training"><p class="nl-learn-title">'
                'Microsoft Learn training</p><ul>' + "".join(lis) + "</ul></section>")

    def family_items(self, p: str) -> list[dict]:
        owner = self.owner(p)
        fam = owner.get("family") if owner else None
        return [x for x in self.catalog["items"] if fam and x.get("family") == fam and x["id"] != (owner or {}).get("id")]

    def hub(self, p: str) -> str:
        """Pattern 8: cards grouped Overview / Build / Train / Labs / Watch / Reference."""
        label = self.label(p)
        if label not in ("Book", "Implementation guide", "Guide", "Brief", "Developer workbook", "Learning path"):
            return ""
        groups: dict[str, list[tuple[str, str]]] = {k: [] for k in ("Overview", "Build", "Train", "Labs", "Watch", "Reference")}
        books = self.book_numbers(p)
        if label == "Book":
            folder = posixpath.dirname(p)
            chapters = [q for q in self.pages if posixpath.dirname(q) == folder and re.match(r"\d\d-", posixpath.basename(q))]
            groups["Overview"] += [(self.title(q), q) for q in chapters[:2]]
            n = books[0] if books else None
            related = [x for x in self.catalog["items"] if n is not None and x["id"] != p and not x["id"].startswith(("path:", "videos:", "docs/training/labs.md"))
                       and n in self.book_numbers(x["id"])]
            for x in related:
                key = {"Implementation guide": "Build", "Companion guide": "Build", "Developer workbook": "Build",
                       "Learning path": "Train"}.get(x["type"])
                if key:
                    groups[key].append((x["title"], x["id"]))
                    if x["type"] == "Learning path":
                        lab = next((l for l in self.catalog["items"] if l["type"] == "Lab set" and l.get("family") == x.get("family")), None)
                        if lab and (lab["title"], lab["id"]) not in groups["Labs"]:
                            groups["Labs"].append((lab["title"], lab["id"]))
            groups["Reference"] += [(self.title(q), q) for q in self.pages
                                    if posixpath.dirname(q) == folder and posixpath.basename(q).startswith("appendix-")]
        else:
            groups["Overview"] += [(self.title(self.books[n]), self.books[n]) for n in books if n in self.books]
            for x in self.family_items(p):
                key = {"Implementation guide": "Build", "Developer workbook": "Build", "Companion guide": "Overview",
                       "Learning path": "Train", "Lab set": "Labs", "Book": "Overview"}.get(x["type"])
                if key and (x["title"], x["id"]) not in groups[key]:
                    groups[key].append((x["title"], x["id"]))
            for _, text, ident in self.gcc_sections(p)[:1]:
                groups["Reference"].append(("GCC availability", f"{p}#{ident}"))
        vids = self.videos.get(p, []) if label != "Book" else [v for q, vs in self.videos.items()
                                                             if q.startswith(posixpath.dirname(p) + "/") for v in vs]
        for v in vids[:3]:
            groups["Watch"].append((v["title"], f"docs/presentations/watch.md?v={v['id']}"))
        if len(vids) > 3:
            groups["Watch"].append((f"All {len(vids)} videos", "docs/presentations/watch.md"))
        if p in self.editions:
            groups["Reference"].append(("Word edition (.docx)", build_catalog_url("downloads/" + self.editions[p])))
        parts = []
        for name, links in groups.items():
            if not links:
                continue
            lis = "".join(f'<li><a href="{esc(href(p, t) if not t.startswith("http") else t)}">{esc(re.sub(r"^Learning path:\s*", "", x))}</a></li>'
                          for x, t in links)
            parts.append(f'<div class="nl-hub-group"><p class="nl-hub-label">{esc(name)}</p><ul>{lis}</ul></div>')
        if len(parts) < 2:
            return ""
        return '<section class="nl-hub" aria-label="Find your way in">' + "".join(parts) + "</section>"

    def task_next(self, p: str) -> list[tuple[str, str, str]]:
        """("Next in this task", "<task>: <next page>", target) for each Common tasks sequence p is in."""
        if not hasattr(self, "_task_seqs"):
            self._task_seqs = task_sequences(self)
        rows = []
        for title, seq in self._task_seqs:
            pages = [t.split("#")[0] for t, _ in seq]
            for i, page in enumerate(pages):
                if page != p:
                    continue
                later = [k for k in range(i + 1, len(seq)) if pages[k] != p]
                if later:
                    target, text = seq[later[0]]
                    rows.append(("Next in this task", f"{title}: {text}", target))
                break
        return rows

    def related(self, p: str) -> str:
        label = self.label(p)
        task_rows = self.task_next(p)
        # Pages of these kinds get the full block; any other page in a Common task gets only its task row.
        full = label in ("Chapter", "Workbook chapter", "Module", "Appendix", "Implementation guide", "Guide")
        if not full and not task_rows:
            return ""
        rows: list[tuple[str, str, str]] = list(task_rows)
        if full:
            sib = self.siblings(p)
            if p in sib and sib.index(p) + 1 < len(sib):
                nxt = sib[sib.index(p) + 1]
                rows.append(("Next" if label != "Module" else "Next module", self.title(nxt), nxt))
            lab = self.labs.get(p, {})
            for q in lab.get("pages", []):
                kind = "Training module" if q.startswith("docs/training/") else "Workbook chapter"
                rows.append((kind, self.title(q) if q in self.meta else Path(q).stem, q))
            for text, target in lab.get("labs", [])[:2]:
                page = target.split("#")[0]
                rows.append(("Lab", f"{text}: {self.title(page)}" if page in self.meta else text, target))
            for v in self.videos.get(p, [])[:2]:
                rows.append(("Video", v["title"], f"docs/presentations/watch.md?v={v['id']}"))
            m = re.search(r"\]\(([^)]*guides/[\w-]+\.md#(?:step|gate)-[^)\s]+)\)", self.body.get(p, ""))
            if m and not p.startswith("docs/books/guides/"):
                target = posixpath.normpath(posixpath.join(posixpath.dirname(p), m.group(1)))
                g = target.split("#")[0]
                step = re.search(r"#(step|gate)-(\d+)", target)
                rows.append(("Guide step", f"{self.title(g)}, {step.group(1).title()} {step.group(2)}" if step else self.title(g), target))
            if label in ("Implementation guide", "Guide"):
                for x in self.family_items(p):
                    if x["type"] in ("Developer workbook", "Learning path", "Lab set"):
                        rows.append((x["type"], re.sub(r"^Learning path:\s*", "", x["title"]), x["id"]))
            for c in self.learn_cards(p, limit=2):
                rows.append((f"Microsoft Learn {c['kind'].lower()}", c["title"], c["url"]))
            for extra in (self.data.get("related", {}).get("pages") or {}).get(p, []):
                rows.append((extra.get("kind", "See also"), extra["title"], extra["href"]))
        if not rows:
            return ""
        seen, lis = set(), []
        for kind, text, target in rows:
            if target in seen:
                continue
            seen.add(target)
            url = target if target.startswith("http") else href(p, target)
            lis.append(f'<li><span class="nl-rel-kind">{esc(kind)}</span> <a href="{esc(url)}">{esc(text)}</a></li>')
        return ('<section class="nl-related" aria-labelledby="nl-related-title"><h2 id="nl-related-title" '
                'class="nl-related-title">Related</h2><ul>' + "".join(lis) + "</ul></section>")

    def context(self, p: str) -> dict:
        label = self.label(p)
        applies = self.applies(p)
        top = [self.pagefind(p, label)]
        if applies:
            top.append(f'<p class="nl-applies"><span class="nl-applies-label">Applies to:</span> {esc(applies)}</p>')
        top += [self.position(p), self.glance(p), self.hub(p)]
        if self.label(p) in ("Book", "Implementation guide", "Guide", "Learning path", "Developer workbook"):
            top.append(self.learn(p))
        gcc = self.gcc_sections(p)
        has_alias = any(i == GCC_ALIAS for _, _, i in gcc)
        tabs = [dict(t) for t in (self.data.get("tabs", {}).get("tabs") or []) if t.get("page") == p]
        return {
            "label": label,
            "top": "".join(x for x in top if x),
            "bottom": self.related(p) + feedback_link(p),
            "gcc_anchor": gcc[0][2] if gcc and not has_alias else None,
            "tabs": tabs,
            # The one status label readers see (scripts/page_status.py), shown by
            # assets/research-banner.lua.
            "status": self.statuses.of(p),
        }

    # ------------------------------------------------------------ generated pages

    def gcc_page(self) -> str:
        groups: dict[str, list[str]] = {}
        order = ["Implementation guide", "Guide", "Book", "Chapter", "Appendix", "Workbook chapter", "Module", "Learning path"]
        for p in self.pages:
            if p.startswith("docs/new-look/"):
                continue
            secs = self.gcc_sections(p)
            if not secs:
                continue
            label = self.label(p)
            group = {"Chapter": "Books", "Appendix": "Books", "Book": "Books", "Implementation guide": "Guides",
                     "Guide": "Guides", "Workbook chapter": "Developer workbooks", "Module": "Training",
                     "Learning path": "Training"}.get(label, "Other pages")
            md = href(GCC_PAGE.as_posix(), p, ext=".md")
            links = ", ".join(f"[{t.strip()}]({md}#{i})" for _, t, i in secs)
            groups.setdefault(group, []).append(f"| [{self.title(p)}]({md}) | {links} |")
        out = [
            "---",
            'title: "GCC availability"',
            'subtitle: "Every section of the workbook that says what Microsoft 365 GCC (Moderate) and commercial Azure offer"',
            'description: "An index of the workbook\'s government-cloud availability sections, by page, generated from the pages\' own headings."',
            "doc-type: reference",
            "hide-description: true",
            "---",
            GENERATED,
            "",
            "The workbook covers Microsoft 365 GCC (Moderate) with commercial Azure. Pages say what is and isn't "
            "available there in their own sections, under several headings. This index lists each one; on this site, "
            f"every page's first such section also answers to `#{GCC_ALIAS}`.",
            "",
        ]
        for g in ["Guides", "Books", "Developer workbooks", "Training", "Other pages"]:
            if g not in groups:
                continue
            out += [f"## {g}", "", "| Page | Sections |", "|---|---|", *groups[g], "",
                    f": {g}: GCC availability sections {{.striped .hover}}", ""]
        return "\n".join(out)

    def plan_pages(self) -> dict[str, str]:
        pages: dict[str, str] = {}
        plans = self.data.get("reading-plans", {}).get("plans") or []
        index = ["---", 'title: "Reading plans"',
                 'subtitle: "A few weeks of reading and labs for each role, in order"',
                 'description: "Reading plans by role, each a few milestones of a week, built from the workbook\'s learning paths, guides, workbooks, books and labs."',
                 "doc-type: section-landing", "hide-description: true", "---", GENERATED, "",
                 "Each plan is a short list of milestones, about a week each, following Microsoft Learn's advice for "
                 "a plan: no milestone over 14 days and no plan over 30 days. The times come from the pages: a learning "
                 "path's stated total, otherwise an estimate from its length. Nothing is tracked.", "",
                 "| Role | What the plan covers | Milestones | Time |", "|---|---|---:|---|"]
        for plan in plans:
            slug = plan["slug"]
            lines = ["---", f'title: "Reading plan: {plan["role"]}"', f'subtitle: "{plan["intro"]}"',
                     f'description: "A reading plan for the {plan["role"].lower()} role, in milestones of about a week."',
                     "doc-type: section-landing", "hide-description: true", "---", GENERATED, ""]
            total = 0
            for i, ms in enumerate(plan["milestones"], 1):
                lines += [f"## {ms['name']}", ""]
                ms_total = 0
                for ident in ms["items"]:
                    it = self.items[ident]
                    minutes = (it.get("reading_minutes") or 0) + (it.get("video_minutes") or 0)
                    ms_total += minutes
                    url = it["url"].replace(".html", ".md") if it["id"].startswith(("path:", "videos:")) else ident
                    link = href((PLANS_DIR / "x.md").as_posix(), url, ext=".md")
                    bits = [it["type"]]
                    if it.get("count"):
                        bits.append(f"{it['count']} {it['unit']}")
                    if minutes:
                        bits.append(("about " if it.get("reading_source") == "estimate" else "") + duration(minutes))
                    desc = it["description"].rstrip()
                    desc += "" if desc.endswith((".", "?", "!")) else "."
                    lines.append(f"- [{re.sub(r'^Learning path:\s*', '', it['title'])}]({link}) ({', '.join(bits)}). {desc}")
                total += ms_total
                lines += ["", f"*Milestone {i}: about {duration(ms_total) or 'a short read'}.*", ""]
            lines += [f"**Whole plan:** about {duration(total)} of reading and video, plus the labs.", ""]
            pages[f"{slug}.md"] = "\n".join(lines)
            index.append(f"| [{plan['role']}]({slug}.md) | {plan['intro']} | {len(plan['milestones'])} | about {duration(total)} |")
        index += ["", ": Reading plans by role {.striped .hover}", ""]
        pages["index.md"] = "\n".join(index)
        return pages


def page_url(p: str) -> str:
    """The published address of a page source (the home page is the site root)."""
    return SITE if p == "docs/new-look/index.md" else SITE + html_of(p)


def feedback_url(page: str = "", search: str = "") -> str:
    """The page-feedback issue form, pre-filled with the page's address or a search's words."""
    title = f"Page feedback: search for {search}" if search else "Page feedback: " + (page.removeprefix(SITE) or "home page")
    q = {"template": "page-feedback.yml", "title": title}
    if page:
        q["page"] = page
    if search:
        q["search"] = search
    return FEEDBACK_FORM + "?" + urllib.parse.urlencode(q)


def feedback_link(p: str) -> str:
    """The line at the foot of every page: one link to the page-feedback form, nothing tracked."""
    return ('<p class="nl-feedback"><a href="' + esc(feedback_url(page_url(p))) + '">Was this page useful? '
            'Tell us on GitHub</a> <span class="nl-feedback-note">(a public issue form; the site collects '
            'nothing else)</span></p>')


def anchors(text: str) -> set[str]:
    """The heading identifiers a page source has: explicit {#id} ones and Pandoc's automatic ones."""
    ids = set(re.findall(r"\{#([\w.-]+)", text))
    for _level, title, attrs in HEADING.findall(text):
        if not attrs or "#" not in attrs:
            ids.add(auto_id(title))
    return ids


def page_label(site: "Site", target: str) -> str:
    """A page's title, with "Book NN, " in front of a book chapter's."""
    path = site.root / target
    meta = site.meta.get(target) or build_catalog.read(path)[0]
    label = str(meta.get("title") or target)
    book = re.match(r"docs/books/b(\d\d)-[^/]+/(?:\d\d|r\d\d)-", target)
    return f"Book {book.group(1)}, {label}" if book else label


def section_title(text: str, anchor: str) -> str:
    """The heading a #anchor names in a page source, without its attributes and code marks."""
    for _level, title, attrs in HEADING.findall(text):
        ids = re.findall(r"#([\w.-]+)", attrs or "")
        if anchor in ids or (not ids and auto_id(title) == anchor):
            return re.sub(r"[`*]", "", title).strip()
    return ""


def task_sequences(site: "Site") -> list[tuple[str, list[tuple[str, str]]]]:
    """Each Common task's pages in order: (task title, [(source path#anchor, link text)]). In-page,
    download and query links are left out: they aren't pages a reader moves on to."""
    out = []
    for t in (site.data.get("tasks") or {}).get("tasks") or []:
        seq = []
        for step in t["steps"]:
            for e in step["links"]:
                link = e["link"]
                if link.startswith(("#", "downloads/")) or "?" in link or link.startswith("docs/new-look/index.md"):
                    continue
                page = link.split("#")[0]
                if not (site.root / page).is_file():
                    continue
                seq.append((link, e.get("label") or page_label(site, page)))
        out.append((t["title"], seq))
    return out


def findings_page(site: "Site") -> str:
    """docs/new-look/findings.md: each assessment kit's findings, routed to the page that fixes them."""
    page = FINDINGS_PAGE.as_posix()
    routes = json.loads((site.root / START_KIT_ROUTES).read_text(encoding="utf-8"))["routes"]
    families = json.loads((site.root / ZTA_FAMILIES).read_text(encoding="utf-8"))["families"]
    psm1 = (site.root / START_KIT_RULES).read_text(encoding="utf-8")
    table = psm1.split("$script:FMPAssessmentRules = [ordered]@{", 1)[1].split("\n}", 1)[0]
    rules = {m.group(1): (m.group(2), m.group(3)) for m in re.finditer(
        r"^\s*'([A-Z-]+)'\s*=\s*@\{\s*Severity\s*=\s*'(\w+)';.*?Title\s*=\s*'((?:[^']|'')*)'", table, re.M)}
    missing = sorted(set(routes) ^ set(rules))
    if missing:
        raise SystemExit(f"{page}: Start Kit rules and routes differ: {', '.join(missing)}")

    def cell(text: str) -> str:
        return str(text).replace("|", "/").replace("''", "'")

    def fixed_in(link: str) -> str:
        target, _, anchor = link.partition("#")
        path = site.root / target
        if not path.is_file():
            raise SystemExit(f"{page}: no page {target}")
        text = path.read_text(encoding="utf-8")
        if anchor and anchor not in anchors(text):
            raise SystemExit(f"{page}: {target} has no #{anchor}")
        where = section_title(text, anchor) if anchor else ""
        if target.startswith("examples/"):
            name = "The kit's README" if target.endswith("README.md") else target
            return f"[{name}{', ' + where if where else ''}]({REPO_BLOB}{link})"
        name = page_label(site, target)
        return f"[{name}{', ' + where if where else ''}]({href(page, link, ext='.md')})"

    lines = ["---", 'title: "From findings to action"',
             'subtitle: "Where each assessment finding gets fixed, who owns it, and what shows it is ready to close"',
             'description: "The routes the workbook\'s assessment kits give their findings: for each Start Kit rule and each '
             'Zero Trust Assessment finding family, the page that remediates it, the owner, and the evidence that shows a '
             'finding is ready for closure."',
             "doc-type: section-landing", "css: new-look.css", "body-classes: fmw-new-look", "hide-description: true",
             "---", GENERATED, "",
             "An assessment says what is wrong; this page says where each finding gets fixed. Two of the workbook's kits "
             "route every finding they raise to the page that remediates it, the owner, and the evidence that shows the "
             "finding is ready for closure. The kits print the same routes in their own reports. A route says where the "
             "work lives, not that a page closes anything: the owner and the assessor decide closure. "
             "This is a step in the [Common task](tasks.md#ad-readiness) for assessing Active Directory retirement "
             "readiness.", "",
             "## The Start Kit: Active Directory retirement readiness {#start-kit}", "",
             f"The [Start Kit]({REPO_BLOB}examples/start-kit/README.md)'s result assessment raises {len(routes)} rules. "
             "Its `ResultFindings.csv` and `ResultAssessment.md` carry each route (`config/finding-routes.json`). "
             "*Nearest page* marks a rule no page gives exact steps for; the route's note says why.", "",
             "| Rule | Severity | What it finds | Fixed in | Owner | Ready for closure when |",
             "|---|---|---|---|---|---|"]
    for rule, r in routes.items():
        sev, title = rules[rule]
        near = " *(nearest page)*" if r.get("confidence") == "low" else ""
        lines.append(f"| `{rule}` | {sev} | {cell(title)} | {fixed_in(r['page'])}{near} | {cell(r['owner'])} | "
                     f"{cell(r['ready'])} |")
    lines += ["", ": The Start Kit's rules and where each is fixed {.striped .hover .fmw-dense}", "",
              "## The Zero Trust Assessment: finding families {#zero-trust}", "",
              f"The [Zero Trust Assessment results kit]({REPO_BLOB}examples/zta-results/README.md) routes each of "
              f"Microsoft's Zero Trust Assessment tests to one of {len(families)} finding families "
              "(`config/finding-families.json`), and its closure register carries the route. A test that matches "
              "no family goes to the program lead to assign.", "",
              "| Family | Fixed in | Owner | Ready for closure when |", "|---|---|---|---|"]
    for f in families.values():
        lines.append(f"| {cell(f['title'])} | {fixed_in(f['page'])} | {cell(f.get('owner', ''))} | "
                     f"{cell(f.get('ready', ''))} |")
    lines += ["", ": Zero Trust Assessment finding families and where each is fixed {.striped .hover .fmw-dense}"]
    return "\n".join(lines)


def tasks_page(site: "Site") -> str:
    """docs/new-look/tasks.md: the ways in by intent, then the common tasks (data/newlook/tasks.yml)."""
    data = site.data.get("tasks") or {}
    page = TASKS_PAGE.as_posix()
    tasks = data.get("tasks") or []
    own = {t["id"] for t in tasks}
    addr = site.root / ADDRESSES
    served = set(addr.read_text(encoding="utf-8").split()) if addr.exists() else set()

    def resolve(entry: dict) -> tuple[str, str]:
        link, label = entry["link"], entry.get("label")
        if link.startswith("#"):
            if link[1:] not in own:
                raise SystemExit(f"{page}: no task {link} in data/newlook/tasks.yml")
            return link, label or next(t["title"] for t in tasks if t["id"] == link[1:])
        if link.startswith("downloads/"):
            if served and link not in served:
                raise SystemExit(f"data/newlook/tasks.yml: the site serves no {link}")
            if not label:
                raise SystemExit(f"data/newlook/tasks.yml: {link} needs a label")
            return posixpath.relpath(link, posixpath.dirname(page)), label
        m = re.match(r"([^#?]*)(\?[^#]*)?(?:#(.*))?$", link)
        target, anchor = m.group(1), m.group(3)
        path = site.root / target
        if target == FINDINGS_PAGE.as_posix():
            text = findings_page(site)   # generated here, so it may not be on disk yet
        elif not path.is_file():
            raise SystemExit(f"data/newlook/tasks.yml: no page {target}")
        else:
            text = path.read_text(encoding="utf-8")
        if anchor and anchor not in anchors(text):
            raise SystemExit(f"data/newlook/tasks.yml: {target} has no #{anchor}")
        if not label:
            meta = site.meta.get(target) or build_catalog.read(path)[0]
            label = str(meta.get("title") or target)
            book = re.match(r"docs/books/b(\d\d)-[^/]+/\d\d-", target)
            if book:
                label = f"Book {book.group(1)}, {label}"
        # Quarto rewrites page.md to page.html only without a query, so a ?query link names the .html.
        return href(page, link, ext=".html" if "?" in link else ".md"), label

    lines = ["---", 'title: "Common tasks"',
             'subtitle: "Where to start, by what you need to do: six common jobs, each a short sequence of pages '
             'the workbook already has"',
             'description: "Ways into the Federal Modernization Workbook by intent (understand, plan, design, assess, '
             'implement, practice, operate) and six common modernization tasks, each a sequence of existing books, '
             'guides and learning paths."',
             "doc-type: section-landing", "css: new-look.css", "body-classes: fmw-new-look", "hide-description: true",
             "---", GENERATED, "",
             "Pick the question you're asking. Each answer is a page the workbook already has; nothing here is "
             "new content, only an order through it. The [plan on the home page](index.md#topics) gives the order "
             "for the whole program; these are the jobs people most often start with.", "",
             "::: {.nl-doors}"]
    for d in data.get("doors") or []:
        link, _ = resolve({"link": d["link"], "label": d["label"]})
        lines.append(f"- [**{d['label']}**]({link}) <span class=\"nl-door-ask\">{d['ask']}</span>")
    lines += [":::", ""]
    for t in tasks:
        lines += [f"## {t['title']} {{#{t['id']}}}", "", f"*For: {t['for']}.*", ""]
        for i, step in enumerate(t["steps"], 1):
            links = [resolve(e) for e in step["links"]]
            lines.append(f"{i}. **{step['text']}.** " + "; ".join(f"[{lab}]({url})" for url, lab in links) + ".")
        lines.append("")
    return "\n".join(lines).rstrip("\n")


HOME = "docs/new-look/index.md"


def _from(to: str) -> str:
    """A link from the home page source (docs/new-look/) to a site path (a page source or .html)."""
    return href(HOME, to)


TOPIC_ORDER = Path("data/newlook/topic-order.yml")


def topic_order(root: Path = ROOT) -> dict:
    """The home page's topic order (data/topic-order.yml): the intro and the groups, in order."""
    return yaml.safe_load((root / TOPIC_ORDER).read_text(encoding="utf-8"))


def topic_groups(root: Path = ROOT) -> list[tuple[str, str, list[dict]]]:
    """The topic hubs (data/topics.yml) in the recommended implementation order
    (data/newlook/topic-order.yml), as (group, reason, topics). A hub the order doesn't
    list yet goes in a last group, "More topics". A topic the group names in `gates` carries
    that gate as `gate` ({text, page})."""
    topics = {t["id"]: t for t in yaml.safe_load((root / "data/topics.yml").read_text(encoding="utf-8"))["topics"]}
    order = topic_order(root)
    groups: list[tuple[str, str, list[dict]]] = []
    seen: set[str] = set()
    for g in order["groups"]:
        missing = [i for i in g["topics"] if i not in topics]
        if missing:
            raise SystemExit(f"{TOPIC_ORDER} names topics data/topics.yml doesn't have: {missing}")
        gates = g.get("gates") or {}
        stray = [i for i in gates if i not in g["topics"]]
        if stray:
            raise SystemExit(f"{TOPIC_ORDER}: gates for topics not in the group {g['title']!r}: {stray}")
        for i, gate in gates.items():
            if not (root / gate["page"].split("#")[0]).exists():
                raise SystemExit(f"{TOPIC_ORDER}: the gate for {i} cites a page that doesn't exist: {gate['page']}")
        groups.append((g["title"], g.get("reason", ""),
                       [dict(topics[i], gate=gates[i]) if i in gates else topics[i] for i in g["topics"]]))
        seen.update(g["topics"])
    rest = [t for i, t in topics.items() if i not in seen]
    if rest:
        groups.append(("More topics", "", sorted(rest, key=lambda t: t["title"].lower())))
    return [g for g in groups if g[2]]


def topic_cards(root: Path = ROOT) -> str:
    """The home page's topics: every topic hub, by group, with how many pages belong to it."""
    members = json.loads((root / "assets/topic-members.json").read_text(encoding="utf-8"))
    count: dict[str, int] = {}
    for page_topics in members.values():
        for m in page_topics:
            count[m["id"]] = count.get(m["id"], 0) + 1
    lines = ["<!-- Generated by scripts/newlook/build_context.py from data/topics.yml, data/newlook/topic-order.yml",
             "     and assets/topic-members.json. Edit those, then run: python scripts/newlook/build_context.py -->",
             "```{=html}", f'<p class="nl-page nl-topic-intro">{" ".join(topic_order(root)["intro"].split())}</p>',
             '<div class="nl-page nl-topic-groups">']
    for group, reason, topics in topic_groups(root):
        lines += ['  <section class="nl-topic-group">',
                  f'    <p class="nl-group-title" role="heading" aria-level="3">{esc(group)}</p>']
        if reason:
            lines.append(f'    <p class="nl-group-reason">{esc(reason)}</p>')
        lines += [
                  f'    <ul class="nl-topic-list" aria-label="{esc(group)}">']
        for t in topics:
            n = count.get(t["id"], 0)
            gate = t.get("gate")
            note = (f'<span class="nl-topic-gate">{esc(gate["text"])} <a href="{_from(gate["page"])}">Why</a></span>'
                    if gate else "")
            lines.append(f'      <li><a href="{_from("docs/topics/" + t["id"] + ".md")}">{esc(t["title"])}</a>'
                         f' <span class="nl-topic-count">{n} {"page" if n == 1 else "pages"}</span>{note}</li>')
        lines += ["    </ul>", "  </section>"]
    lines += ["</div>", '<p class="nl-more nl-page"><a href="' + _from("docs/topics/index.md") + '">All topics, compared</a>'
              " · The count is the pages that belong to each topic.</p>", "```"]
    return "\n".join(lines)


def _plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n} {one if n == 1 else (many or one + 's')}"


def role_tiles(site: "Site") -> str:
    """The home page's roles: each role's reading plan, and its learning paths on Browse.
    A role with no learning path shows its `start` links (data/catalog-overrides.yml) instead."""
    plans = {p["role"]: p["slug"] for p in site.data.get("reading-plans", {}).get("plans") or []}
    items = site.catalog["items"]
    lines = ["<!-- Generated by scripts/newlook/build_context.py from the catalog's roles (data/catalog-overrides.yml)",
             "     and data/newlook/reading-plans.yml. Edit those, then run: python scripts/newlook/build_context.py -->",
             "```{=html}", '<div class="nl-page"><ul class="nl-tiles nl-role-tiles" aria-label="Roles">']
    for r in site.catalog["roles"]:
        name = r["name"]
        paths = sum(1 for i in items if i["type"] == "Learning path" and name in i["roles"])
        plan = _from(f"{PLANS_DIR.as_posix()}/{plans[name]}.md") if name in plans else None
        title = f'<a href="{plan}">{esc(name)}</a>' if plan else esc(name)
        links = []
        if paths:
            q = "browse.html?type=Learning+path&role=" + name.replace(" ", "+")
            links.append(f'<a href="{esc(q)}">{_plural(paths, "learning path")}</a>')
        else:
            links += [f'<a href="{_from(s["href"])}">{esc(s["text"])}</a>' for s in r.get("start") or []]
        if plan:
            links.append(f'<a href="{plan}">Reading plan</a>')
        lines += ['  <li class="nl-tile">',
                  f'    <p class="nl-tile-title" role="heading" aria-level="3">{title}</p>',
                  f'    <p class="nl-tile-desc">{esc(r.get("blurb") or "")}</p>',
                  f'    <p class="nl-tile-links">{" · ".join(links)}</p>',
                  "  </li>"]
    lines += ["</ul></div>", "```"]
    return "\n".join(lines)


def start_cards(site: "Site") -> str:
    """The home page's "Start with these": the catalog's foundational resources
    (data/catalog-overrides.yml `foundational`), in that list's order."""
    items = sorted((i for i in site.catalog["items"] if i.get("tier") == "Foundational"),
                   key=lambda i: i.get("foundational_rank") or 0)
    lines = ["<!-- Generated by scripts/newlook/build_context.py from the catalog (foundational: in",
             "     data/catalog-overrides.yml). Edit that, then run: python scripts/newlook/build_context.py -->",
             "```{=html}", '<div class="nl-page">', '  <ul class="nl-grid nl-featured nl-start" aria-label="Start with these">']
    for i in items:
        kind = re.sub(r"[^a-z0-9]+", "-", i["type"].lower())
        lines += [f'    <li class="nl-card nl-type-{kind}">',
                  f'      <p class="nl-card-type">{esc(i["type"])}</p>',
                  f'      <p class="nl-card-title" role="heading" aria-level="3"><a href="{_from(i["url"])}">{esc(i["title"])}</a></p>',
                  f'      <p class="nl-card-desc">{esc(i.get("description") or "")}</p>',
                  "    </li>"]
    lines += ["  </ul>",
              '  <p class="nl-more"><a href="browse.html?tier=Foundational&amp;tier=Recommended">Everything foundational or recommended</a>'
              " · the program's case and roadmap, the federal requirements, Zero Trust and governance whatever the cloud, and the three gates</p>",
              "</div>", "```"]
    return "\n".join(lines)


def path_cards(site: "Site") -> str:
    """The home page's featured learning paths (the catalog's `featured`), with each path's facts."""
    items = site.catalog["items"]
    paths = [i for i in items if i["type"] == "Learning path"]
    featured = [i for i in paths if i.get("featured")]
    lines = ["<!-- Generated by scripts/newlook/build_context.py from the catalog (featured: in",
             "     data/catalog-overrides.yml). Edit that, then run: python scripts/newlook/build_context.py -->",
             "```{=html}", '<div class="nl-page">', '  <ul class="nl-grid nl-featured" aria-label="Featured learning paths">']
    for i in featured:
        facts = []
        if i.get("count"):
            facts.append(_plural(i["count"], build_catalog_unit(i["unit"]), i["unit"]))
        if i.get("reading_minutes"):
            facts.append(("About " if i.get("reading_source") == "estimate" else "") + duration(i["reading_minutes"]) + " reading")
        if i.get("video_minutes"):
            facts.append(duration(i["video_minutes"]) + " of video")
        title = re.sub(r"^Learning path:\s*", "", i["title"])
        lines += ['    <li class="nl-card nl-type-learning-path">',
                  f'      <p class="nl-card-title" role="heading" aria-level="3"><a href="{_from(i["url"])}">{esc(title)}</a></p>',
                  f'      <p class="nl-card-desc">{esc(i.get("description") or "")}</p>']
        if facts:
            lines.append('      <ul class="nl-card-meta" aria-label="Details">' + "".join(f"<li>{esc(f)}</li>" for f in facts) + "</ul>")
        lines.append("    </li>")
    lines += ["  </ul>",
              f'  <p class="nl-more"><a href="browse.html?includes=Learning+path">All {_plural(len(paths), "learning path")}</a>'
              " · each a short series of modules, in order, with a lab you run on a laptop and one you can repeat in a test tenant</p>",
              "</div>", "```"]
    return "\n".join(lines)


UNIT_ONE = {"modules": "module", "chapters": "chapter", "labs": "lab", "videos": "video", "gates": "gate", "steps": "step"}


def build_catalog_unit(unit: str) -> str:
    return UNIT_ONE.get(unit, unit)


def catalog_counts(site: "Site") -> str:
    """One sentence of catalog counts: the resources by type, the learning paths through them,
    and the labs and videos that come with them, each a link to Browse filtered to it."""
    items = site.catalog["items"]
    cards = [i for i in items if i.get("card", True)]
    parts = []
    for t in site.catalog["facets"]["type"]:
        mine = [i for i in cards if i["type"] == t]
        if mine:
            parts.append(f'<a href="{esc("browse.html?type=" + t.replace(" ", "+"))}">{esc(_plural(len(mine), t.lower()))}</a>')
    listed = ", ".join(parts[:-1]) + " and " + parts[-1] if len(parts) > 1 else "".join(parts)
    paths = [i for i in cards if i["type"] == "Learning path"]
    labs = sum(i.get("count") or 0 for i in items if i["type"] == "Lab set")
    videos = sum(i.get("count") or 0 for i in items if i["type"] == "Video series")
    return (f'<a href="browse.html">Browse</a> lists {len(cards) - len(paths)} resources, each a whole book, guide or '
            f"workbook rather than a page: {listed}; "
            f'<a href="browse.html?includes=Learning+path">{_plural(len(paths), "learning path")}</a> run through them, '
            f'with <a href="browse.html?includes=Labs">{labs} labs</a> and '
            f'<a href="browse.html?includes=Video">{videos} narrated videos</a>.')


def _section(home: str, pattern: str) -> str:
    m = re.search(pattern, home, re.S)
    if not m:
        raise SystemExit(f"index.qmd has no {pattern!r}: update scripts/newlook/build_context.py")
    return m.group(1)


def _from_home(link: str) -> str:
    """A link on the classic home (index.qmd, at the site root) as seen from docs/new-look/."""
    if re.match(r"[a-z]+:", link) or link.startswith("#"):
        return link
    return "../../" + link


def home_pitch(root: Path = ROOT) -> tuple[str, str]:
    """The classic home's headline and pitch (index.qmd), as Markdown for the home's front matter."""
    home = (root / "index.qmd").read_text(encoding="utf-8")
    hero = _section(home, r'<section class="mw-hero">(.*?)</section>')
    h1 = re.sub(r"</?em>", "*", _section(hero, r"<h1>(.*?)</h1>"))
    sub = " ".join(_section(hero, r'<p class="hero-sub">(.*?)</p>').split())
    return h1, sub


def home_more(site: "Site") -> str:
    """Below the fold: the catalog counts, and the classic home's briefing and kit buttons (index.qmd)."""
    home = (site.root / "index.qmd").read_text(encoding="utf-8")
    hero = _section(home, r'<section class="mw-hero">(.*?)</section>')
    buttons = []
    for link, attrs, text in re.findall(r'<a class="[^"]*" href="([^"]+)"([^>]*)>(.*?)</a>', hero):
        if text in INTRO_BUTTONS:
            title = re.search(r'title="([^"]*)"', attrs)
            buttons.append(f'<a href="{_from_home(link)}"' + (f' title="{title.group(1)}"' if title else "") + f">{text}</a>")
    missing = [b for b in INTRO_BUTTONS if b not in "".join(buttons)]
    if missing:
        raise SystemExit(f"index.qmd has no button {missing}: update INTRO_BUTTONS")
    links = [f'<a href="{_from(p)}">{t}</a>' for t, p in (
        ("Common tasks", "docs/new-look/tasks.md"), ("From findings to action", "docs/new-look/findings.md"),
        ("Reading plans", "docs/new-look/plans/index.md"),
        ("Full-text search", "docs/new-look/search.md"),
        ("GCC availability", "docs/new-look/gcc-availability.md"), ("Workbook Map", "workbook-map.qmd"),
        ("Downloads", "docs/downloads.md"))]
    lines = ["<!-- Generated by scripts/newlook/build_context.py from the catalog and index.qmd (the classic home",
             "     page's buttons). Run: python scripts/newlook/build_context.py -->",
             "```{=html}", '<div class="nl-page nl-more-ways">',
             f'  <p class="nl-counts">{catalog_counts(site)}</p>',
             f'  <p class="nl-quick"><span class="nl-quick-label">Get started:</span> {" · ".join(buttons)}</p>',
             f'  <p class="nl-quick"><span class="nl-quick-label">Also:</span> {" · ".join(links)}</p>',
             "</div>", "```"]
    return "\n".join(lines)


def home_checked(root: Path = ROOT) -> str:
    """The classic home's "Built to be checked" band (index.qmd)."""
    home = (root / "index.qmd").read_text(encoding="utf-8")
    band = _section(home, r'<section class="mw-section band" id="by-the-numbers">(.*?)</section>')
    title = _section(band, r'<h2 class="section-title">(.*?)</h2>')
    body = _section(band, r'<p class="section-body">(.*?)</p>')
    stats = re.findall(r'<div class="phase-num">(.*?)</div><div class="phase-name">(.*?)</div>'
                       r'<div class="phase-desc">(.*?)</div>', band)
    if not stats:
        raise SystemExit("index.qmd's by-the-numbers band has no figures: update scripts/newlook/build_context.py")
    checked = ["<!-- Generated by scripts/newlook/build_context.py from index.qmd (the classic home page).",
               "     Edit index.qmd, then run: python scripts/newlook/build_context.py -->",
               "```{=html}", '<div class="nl-page nl-checked">',
               f'  <p class="nl-checked-title" role="heading" aria-level="2">{title}</p>',
               f'  <p>{body}</p>', '  <ul class="nl-checked-stats">']
    for num, name, desc in stats:
        checked.append(f'    <li><span class="nl-checked-num">{num}</span> <span class="nl-checked-name">{name}</span>'
                       f' <span class="nl-checked-desc">{desc}</span></li>')
    checked += ["  </ul>", "</div>", "```"]
    return "\n".join(checked)


def home_page(root: Path = ROOT) -> str:
    """docs/new-look/index.md with its title and subtitle set to the classic home's headline and pitch."""
    text = (root / HOME).read_bytes().decode("utf-8")
    h1, sub = home_pitch(root)
    for key, value in (("title", h1), ("subtitle", sub)):
        line = f"{key}: " + json.dumps(value, ensure_ascii=False)
        text = re.sub(rf"(?m)^{key}: [^\r\n]*", lambda _m: line, text, count=1)
    return text


def build_catalog_url(path: str) -> str:
    return "https://whalermike.github.io/modernization-workbook/" + path


def generated(site: Site) -> dict[Path, str]:
    out = {GCC_PAGE: site.gcc_page() + "\n", START_INCLUDE: start_cards(site) + "\n",
           TOPICS_INCLUDE: topic_cards(site.root) + "\n",
           ROLES_INCLUDE: role_tiles(site) + "\n", PATHS_INCLUDE: path_cards(site) + "\n",
           MORE_INCLUDE: home_more(site) + "\n", CHECKED_INCLUDE: home_checked(site.root) + "\n",
           Path(HOME): home_page(site.root)}
    for name, text in site.plan_pages().items():
        out[PLANS_DIR / name] = text + "\n"
    if site.data.get("tasks"):
        out[TASKS_PAGE] = tasks_page(site) + "\n"
    if (site.root / START_KIT_ROUTES).exists() and (site.root / ZTA_FAMILIES).exists():
        out[FINDINGS_PAGE] = findings_page(site) + "\n"
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if the generated New Look pages are out of date")
    args = ap.parse_args(argv)
    site = Site(ROOT)
    pages = generated(site)
    stale = [p for p, text in pages.items()
             if not (ROOT / p).exists() or (ROOT / p).read_text(encoding="utf-8") != text]
    if args.check:
        for p in stale:
            print(f"{p.as_posix()} is out of date: run python scripts/newlook/build_context.py", file=sys.stderr)
        return 1 if stale else 0
    for p in stale:
        (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
        (ROOT / p).write_text(pages[p], encoding="utf-8", newline="\n")
        print(f"Wrote {p.as_posix()}")
    ctx_root = ROOT / CONTEXT
    if ctx_root.exists():
        shutil.rmtree(ctx_root)
    for p in site.pages:
        f = ctx_root / (p + ".json")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(site.context(p), ensure_ascii=False), encoding="utf-8")
    print(f"Wrote the New Look context for {len(site.pages)} pages to {CONTEXT.as_posix()}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
