#!/usr/bin/env python3
"""Build the site's downloadable Word bundles from the source Markdown.

Every bundle is defined in scripts/bundles.yml by an ordered page manifest.
The script builds each one directly from the source .md files (not from
Quarto's rendered .docx output), with a title page, a Word table of contents,
and every referenced image embedded at its position with its caption.

Usage (from anywhere in the repo; needs Quarto, which bundles pandoc, and
rsvg-convert if any bundled page uses an SVG image):

    python3 scripts/build_bundles.py                    # build every bundle
    python3 scripts/build_bundles.py --only Book_07-bundle.docx
    python3 scripts/build_bundles.py --list             # show manifests, build nothing
    python3 scripts/build_bundles.py --out DIR --jobs N
    python3 scripts/build_bundles.py --chapters _site   # also one file per page
    python3 scripts/build_bundles.py --word-index       # rewrite assets/word-downloads.json

Default output directory: _site/downloads (the site's /downloads/ URL).
The "Deploy Quarto Site" workflow runs
`python3 scripts/build_bundles.py --out _site/downloads --chapters _site`.

Chapter files (--chapters SITE): every page that is in a bundle also gets its
own Word file, built the same way as the bundles (title page, filled table of
contents, embedded diagrams with captions, web-only navigation removed, a
Notes section). It is written to SITE/<page path>.docx, the file the page's
"Other Formats > MS Word" link points at, replacing Quarto's own per-page
render of that page. The cover shows the page title and, under it, the book
or bundle the page belongs to (the first bundle that lists the page).

For each bundle the script:
  1. Expands the manifest (see "Manifest rules" in bundles.yml). Only pages
     the site actually publishes (per `project.render` in _quarto.yml) are
     included. A missing literal page fails the build; glob entries simply
     follow the folder, so deleting a page never breaks the build.
  2. Prepares each page: drops the YAML front matter, resolves Quarto
     `{{< meta >}}` and `{{< include >}}` shortcodes, turns `{{< fmw-video >}}`
     into a link to the video, and adds the page title
     as a heading if the body has no level-1 heading.
  3. Resolves every image relative to the page that references it. A missing
     image fails the build. SVGs are converted to PNG, and files whose
     extension does not match their content are copied with the right one.
  4. Runs pandoc once over the pages with scripts/bundle-filter.lua, which
     removes web-only navigation, download callouts and listings, and turns
     links to other pages into plain text.
  5. Saves each embedded PNG with a 256-color palette where that doesn't show
     (small_png; needs Pillow), which more than halves the Word files. Then
     verifies that every referenced image is embedded in the .docx.
  6. For a book (root docs/books/bNN-*), puts the book's cover illustration
     (docs/images/covers/light/, from scripts/covers/build_covers.py) above
     the title, on the bundle and on each of its chapter files.

  7. Lays the file out: whole tables, repeated heading rows, running headers,
     and, for a file of several pages, chapter opening pages, notes at the end
     and the version history as an appendix (--notes and --no-toc change
     that). CONTRIBUTING.md, "How the Word files are laid out", has the rules.

Download (Word) links: assets/word-downloads.json maps each bundled page to
its chapter file and its bundle. assets/fmw-word-download.lua reads it and
assets/partials/title-block.html shows "Download (Word)" under the page title.
Rewrite it with --word-index after changing bundles.yml (a unit test checks it
is current). Published pages no bundle lists must be named under `site_only`
in bundles.yml; any other is reported (see uncovered_pages).

After building everything, the script checks that every download link to
downloads/*.docx on a published page points at a file that was built, and
fails if one does not.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

try:
    from PIL import Image, ImageChops
except ImportError:            # the images then go in at full size (see small_png)
    Image = None

REPO = Path(__file__).resolve().parent.parent
CONFIG = REPO / "scripts/bundles.yml"
FILTER = REPO / "scripts/bundle-filter.lua"
TABLES = REPO / "assets/landscape.lua"   # balanced table widths; landscape for wide tables
DEFAULT_OUT = REPO / "_site/downloads"
WORD_INDEX = REPO / "assets/word-downloads.json"   # read by assets/fmw-word-download.lua
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".bmp", ".tif", ".tiff", ".emf", ".wmf"}
GLOB_CHARS = set("*?[")


# ---------------------------------------------------------------- utilities

def log(msg: str) -> None:
    print(msg, flush=True)


def warn(msg: str) -> None:
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::warning::{msg}", flush=True)
    else:
        print(f"WARNING: {msg}", file=sys.stderr, flush=True)


class BuildError(Exception):
    pass


def fail(msg: str) -> None:
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::error::{msg}", flush=True)
    print(f"ERROR: {msg}", file=sys.stderr, flush=True)
    sys.exit(1)


def rel(p: Path) -> str:
    try:
        return p.relative_to(REPO).as_posix()      # posix, so the render globs also match on Windows
    except ValueError:
        return str(p)


def natural_key(s: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def glob_regex(pattern: str) -> re.Pattern:
    """Translate a path glob (with ** for any number of folders) to a regex."""
    out, i = "", 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**/", i):
            out += r"(?:.*/)?"
            i += 3
            continue
        if pattern.startswith("**", i):
            out += r".*"
            i += 2
            continue
        if c == "*":
            out += r"[^/]*"
        elif c == "?":
            out += r"[^/]"
        elif c == "[":
            j = pattern.index("]", i)
            out += pattern[i:j + 1]
            i = j
        else:
            out += re.escape(c)
        i += 1
    return re.compile(out + r"\Z")


# ------------------------------------------------------ table of contents

TOC_FIELD = re.compile(
    r'<w:p><w:r><w:fldChar w:fldCharType="begin"[^>]*/>(<w:instrText[^>]*>TOC [^<]*</w:instrText>)'
    r'<w:fldChar w:fldCharType="separate"\s*/><w:fldChar w:fldCharType="end"\s*/></w:r></w:p>')
PARAGRAPH = re.compile(r"<w:p>(?:(?!</w:p>).)*?</w:p>", re.S)
HEADING = re.compile(r'<w:p><w:pPr><w:pStyle w:val="Heading(\d)"\s*/>.*?</w:pPr>', re.S)
TOC_STYLES = "".join(
    f'<w:style w:type="paragraph" w:styleId="TOC{n}"><w:name w:val="toc {n}"/><w:basedOn w:val="Normal"/>'
    f'<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/>'
    f'<w:pPr><w:spacing w:before="{120 if n == 1 else 0}" w:after="0"/><w:ind w:left="{(n - 1) * 240}"/></w:pPr>'
    f'{"<w:rPr><w:b/></w:rPr>" if n == 1 else ""}</w:style>'
    for n in range(1, 4))


def fill_toc(docx: Path, depth: int) -> int:
    """Give pandoc's empty TOC field a cached result, so the contents show on open.

    pandoc writes the TOC as a field with no result: Word shows an empty table
    until someone updates fields, and Protected View (every downloaded file)
    never does. This bookmarks each heading down to `depth`, writes one
    hyperlinked entry per heading as the field's result, and adds the TOC
    paragraph styles. The field stays dirty, so Word still offers to update it
    and add page numbers. Returns the number of entries written.
    """
    with zipfile.ZipFile(docx) as z:
        infos = z.infolist()
        parts = {i.filename: z.read(i) for i in infos}
    doc = parts["word/document.xml"].decode("utf-8")
    field = TOC_FIELD.search(doc)
    if not field:
        return 0
    ids = [int(x) for x in re.findall(r'<w:bookmarkStart w:id="(\d+)"', doc)]
    next_id = max(ids, default=0) + 1
    entries = []

    def mark(m: re.Match) -> str:
        nonlocal next_id
        para = m.group(0)
        h = HEADING.match(para)
        if not h or int(h.group(1)) > depth:
            return para
        text = "".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", para))
        if not text.strip():
            return para
        name = f"_Toc{next_id:08d}"
        entries.append((int(h.group(1)), name, text))
        marked = (para[:h.end()] + f'<w:bookmarkStart w:id="{next_id}" w:name="{name}"/>'
                  + para[h.end():-len("</w:p>")] + f'<w:bookmarkEnd w:id="{next_id}"/></w:p>')
        next_id += 1
        return marked

    body = PARAGRAPH.sub(mark, doc[field.end():])
    if not entries:
        return 0
    begin = ('<w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
             f'<w:r>{field.group(1)}</w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>')
    end = '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
    toc = "".join(
        f'<w:p><w:pPr><w:pStyle w:val="TOC{level}"/></w:pPr>{begin if i == 0 else ""}'
        f'<w:hyperlink w:anchor="{name}" w:history="1"><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:hyperlink>'
        f'{end if i == len(entries) - 1 else ""}</w:p>'
        for i, (level, name, text) in enumerate(entries))
    parts["word/document.xml"] = (doc[:field.start()] + toc + body).encode("utf-8")
    styles = parts["word/styles.xml"].decode("utf-8")
    if 'w:styleId="TOC1"' not in styles:
        parts["word/styles.xml"] = styles.replace("</w:styles>", TOC_STYLES + "</w:styles>").encode("utf-8")
    tmp = docx.with_name(docx.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            z.writestr(info, parts[info.filename], compress_type=zipfile.ZIP_DEFLATED)
    tmp.replace(docx)
    return len(entries)


# Word measures in twentieths of a point: a portrait page has 12,960 of text height and 9,360 of width.
PAGE_HEIGHT, PAGE_WIDTH = 12960, 9360
KEEP_WHOLE = 0.5           # a table up to this share of a page moves to the next page rather than split
BOOK_STYLES = """
<w:style w:type="paragraph" w:customStyle="1" w:styleId="ChapterNumber"><w:name w:val="Chapter Number"/><w:basedOn w:val="Normal"/><w:next w:val="Heading1"/><w:pPr><w:keepNext/><w:pageBreakBefore/><w:spacing w:before="1800" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:asciiTheme="majorHAnsi" w:hAnsiTheme="majorHAnsi"/><w:color w:val="0078D4"/><w:sz w:val="144"/><w:szCs w:val="144"/></w:rPr></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="ChapterSummary"><w:name w:val="Chapter Summary"/><w:basedOn w:val="Normal"/><w:pPr><w:pBdr><w:top w:val="single" w:sz="12" w:space="12" w:color="0078D4"/></w:pBdr><w:spacing w:before="240" w:after="480"/></w:pPr><w:rPr><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:style>
<w:style w:type="paragraph" w:customStyle="1" w:styleId="ChapterLabel"><w:name w:val="Chapter Label"/><w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="80"/></w:pPr><w:rPr><w:b/><w:color w:val="0F4761"/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr></w:style>
"""
OPENER_END = "<!--fmw-opener-end-->"


def rewrite(docx: Path, change) -> None:
    """Apply change(name, text) to the document and styles parts of a Word file."""
    tmp = docx.with_name(docx.name + ".tmp")
    with zipfile.ZipFile(docx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = zin.read(info)
            if info.filename in ("word/document.xml", "word/styles.xml"):
                data = change(info.filename, data.decode("utf-8")).encode("utf-8")
            zout.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    tmp.replace(docx)


def table_height(tbl: str) -> float:
    """A table's height on a portrait page, estimated from its text and column widths."""
    cols = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"', tbl)]
    if not cols:
        return PAGE_HEIGHT
    small = "TableSmall" in tbl
    char, line = (100, 270) if small else (120, 320)       # one character's width, one line's height
    scale, height = PAGE_WIDTH / sum(cols), 0.0
    for row in re.findall(r"<w:tr>.*?</w:tr>", tbl, re.S):
        lines = 1
        for width, cell in zip(cols, re.findall(r"<w:tc>.*?</w:tc>", row, re.S)):
            room = max(4, (width * scale - 216) / char)
            paras = ["".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", p)) for p in re.findall(r"<w:p>.*?</w:p>", cell, re.S)]
            lines = max(lines, sum(max(1, -(-len(t) // room)) for t in paras))
        height += lines * line + 232                       # cell margins and paragraph spacing
    return height


def keep_with_next(para_xml: str) -> str:
    """The same paragraphs, each kept on the page of the one that follows."""
    return re.sub(r'(<w:p><w:pPr><w:pStyle w:val="[^"]+"\s*/>)(?!<w:keepNext)', r"\1<w:keepNext/>",
                  re.sub(r"<w:p>(?!<w:pPr>)", '<w:p><w:pPr><w:pStyle w:val="Compact"/></w:pPr>', para_xml))


def tidy_tables(doc: str) -> str:
    """Keep each table on one page where it fits, and split the others cleanly.

    Every table repeats its header row on each page (pandoc marks it) and never splits a
    row. A table up to KEEP_WHOLE of a page keeps all its rows together, so Word moves it to
    the next page rather than split it. A longer one keeps its header with the first two rows
    and its last two rows together, so no page starts or ends with a stray row.
    """
    def one(m: re.Match) -> str:
        tbl = m.group(0)
        if tbl.count("<w:tbl>") > 1:
            return tbl
        rows = re.findall(r"<w:tr>.*?</w:tr>", tbl, re.S)
        whole = table_height(tbl) <= KEEP_WHOLE * PAGE_HEIGHT
        out = []
        for i, row in enumerate(rows):
            if "<w:cantSplit" not in row:
                row = (row.replace("<w:trPr>", "<w:trPr><w:cantSplit/>", 1) if "<w:trPr>" in row
                       else row.replace("<w:tr>", "<w:tr><w:trPr><w:cantSplit/></w:trPr>", 1))
            if i < len(rows) - 1 and (whole or i < 2 or i == len(rows) - 2):
                row = keep_with_next(row)
            out.append(row)
        return tbl[:tbl.index("<w:tr>")] + "".join(out) + "</w:tbl>"
    doc = re.sub(r"<w:tbl>.*?</w:tbl>", one, doc, flags=re.S)
    # The line that introduces a table ("... as four tracks:") stays with it.
    intro = (r'(<w:p><w:pPr><w:pStyle w:val="(?:FirstParagraph|BodyText)"\s*/>)((?:(?!</w:p>).)*?:</w:t></w:r></w:p>)'
             r'(?=\s*(?:<w:p><w:pPr><w:pStyle w:val="TableCaption"|<w:tbl>))')
    return re.sub(intro, r"\1<w:keepNext/>\2", doc, flags=re.S)


SECTION = re.compile(r"<w:sectPr.*?</w:sectPr>", re.S)
LONG_LISTING = 25                  # lines
MAX_IMAGE = int(6.5 * 914400)      # an image's height limit: taller ones leave most of the page before them empty


def tidy_pages(doc: str) -> str:
    """Running headers and page numbers in every section, no stranded heading, no image taller than its page."""
    sections = list(SECTION.finditer(doc))
    refs = "".join(re.findall(r"<w:(?:header|footer)Reference[^>]*/>", sections[-1].group(0))) if sections else ""
    if refs:                       # a landscape table ends a section, and those ends carried no header
        doc = SECTION.sub(lambda m: m.group(0) if "Reference " in m.group(0)
                          else re.sub(r"^<w:sectPr[^>]*>", lambda t: t.group(0) + refs, m.group(0)), doc)

    # A heading (and one line of text) right before a landscape table goes onto the table's page.
    para = r"<w:p>(?:(?!</w:p>).)*?</w:p>"
    gap = r"(?:\s|<w:bookmark(?:Start|End)[^>]*>)*"
    doc = re.sub(rf'((?:<w:bookmarkStart[^>]*>\s*)*<w:p><w:pPr><w:pStyle w:val="Heading[2-4]"\s*/>(?:(?!</w:p>).)*?</w:p>'
                 rf'{gap}(?:(?!<w:p><w:pPr><w:(?:pStyle w:val="Heading|sectPr)){para}{gap})?)'
                 r'(<w:p><w:pPr><w:sectPr>(?:(?!</w:sectPr>).)*?w:w="12240" w:h="15840"(?:(?!</w:sectPr>).)*?</w:sectPr></w:pPr></w:p>)',
                 r"\2\1", doc, flags=re.S)
    # Two landscape tables in a row then have an empty portrait page between them: join their sections.
    end = r"<w:p><w:pPr><w:sectPr>(?:(?!</w:sectPr>).)*?%s(?:(?!</w:sectPr>).)*?</w:sectPr></w:pPr></w:p>"
    doc = re.sub(end % 'w:orient="landscape"' + rf"({gap})" + end % 'w:w="12240" w:h="15840"', r"\1", doc, flags=re.S)

    # A code listing longer than half a page may split, or it leaves its heading alone on a page.
    doc = re.sub(r'(<w:p><w:pPr><w:pStyle w:val="SourceCode"\s*/>)((?:(?!</w:p>).)*</w:p>)',
                 lambda m: m.group(1) + '<w:keepLines w:val="0"/>' + m.group(2)
                 if m.group(2).count("<w:br") > LONG_LISTING else m.group(0), doc, flags=re.S)

    def fit(m: re.Match) -> str:
        xml = m.group(0)
        w, h = map(int, re.search(r'<wp:extent cx="(\d+)" cy="(\d+)"', xml).groups())
        if h <= MAX_IMAGE:
            return xml
        size = f'cx="{w * MAX_IMAGE // h}" cy="{MAX_IMAGE}"'
        return re.sub(r'(<(?:wp:extent|a:ext) )cx="\d+" cy="\d+"', lambda t: t.group(1) + size, xml)
    return re.sub(r"<w:drawing>.*?</w:drawing>", fit, doc, flags=re.S)


def break_before(doc: str, at: int) -> str:
    """Start the paragraph at or after position `at` on a new page."""
    m = re.compile(r"(?:\s|<w:bookmark(?:Start|End)[^>]*>)*<w:p>(<w:pPr>(?:<w:pStyle [^>]*>)?)?").match(doc, at)
    if not m:                                              # a table comes next
        return doc[:at] + '<w:p><w:r><w:br w:type="page"/></w:r></w:p>' + doc[at:]
    if m.group(1):
        return doc[:m.end()] + "<w:pageBreakBefore/>" + doc[m.end():]
    return doc[:m.end()] + "<w:pPr><w:pageBreakBefore/></w:pPr>" + doc[m.end():]


def book_layout(docx: Path) -> None:
    """New pages for the contents list, each chapter opening, the text after it and the back matter."""
    def change(name: str, text: str) -> str:
        if name == "word/styles.xml":
            for style in ("ChapterNumber", "ChapterSummary", "ChapterLabel"):
                text = re.sub(rf'<w:style [^>]*w:styleId="{style}".*?</w:style>', "", text, flags=re.S)
            return text.replace("</w:styles>", BOOK_STYLES + "</w:styles>")
        while OPENER_END in text:
            at = text.index(OPENER_END)
            text = break_before(text[:at] + text[at + len(OPENER_END):], at)
        starts = [m.start() for m in re.finditer(r'<w:p><w:pPr><w:pStyle w:val="(?:Heading1|TOCHeading)"\s*/>', text)]
        for at in reversed(starts):
            before = re.sub(r"(?:\s|<w:bookmark(?:Start|End)[^>]*>)*$", "", text[max(0, at - 1500):at])
            if 'w:val="ChapterNumber"' not in before[before.rfind("<w:p>"):]:
                text = break_before(text, at)
        # No running header or footer on the cover.
        return SECTION.sub(lambda m: m.group(0).replace("</w:sectPr>", "<w:titlePg/></w:sectPr>")
                           if "<w:titlePg" not in m.group(0) else m.group(0), text, count=1)
    rewrite(docx, change)


COVERS = REPO / "docs/images/covers/light"   # scripts/covers/build_covers.py
COVER_STYLE = "Cover Art"


def book_cover(root: Path) -> Path | None:
    """The light cover illustration of the book a bundle's root folder is, if any."""
    try:
        parts = root.resolve().relative_to(REPO / "docs/books").parts
    except ValueError:
        return None
    if len(parts) != 1 or not re.fullmatch(r"b\d\d-[\w-]+", parts[0]):
        return None
    svg = COVERS / f"{parts[0]}.svg"
    return svg if svg.exists() else None


def place_cover(docx: Path) -> bool:
    """Move the cover paragraph (custom style "Cover Art", first in the body) above the title."""
    with zipfile.ZipFile(docx) as z:
        infos = z.infolist()
        parts = {i.filename: z.read(i) for i in infos}
    doc = parts["word/document.xml"].decode("utf-8")
    style_id = COVER_STYLE.replace(" ", "")
    cover = re.search(rf'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="{style_id}"\s*/>(?:(?!</w:p>).)*?</w:p>', doc, re.S)
    title = re.search(r'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="Title"\s*/>', doc, re.S)
    if not cover or not title or title.start() > cover.start():
        return False
    para = cover.group(0)
    doc = doc[:cover.start()] + doc[cover.end():]
    doc = doc[:title.start()] + para + doc[title.start():]
    parts["word/document.xml"] = doc.encode("utf-8")
    tmp = docx.with_name(docx.name + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for info in infos:
            z.writestr(info, parts[info.filename], compress_type=zipfile.ZIP_DEFLATED)
    tmp.replace(docx)
    return True


def find_pandoc() -> list[str]:
    if shutil.which("quarto"):
        return ["quarto", "pandoc"]
    if shutil.which("pandoc"):
        return ["pandoc"]
    fail("neither quarto nor pandoc is on PATH")
    return []


# ------------------------------------------------- what the site publishes

class RenderRules:
    """The subset of _quarto.yml `project.render` rules that matters here."""

    def __init__(self) -> None:
        cfg = yaml.safe_load((REPO / "_quarto.yml").read_text())
        rules = (cfg.get("project") or {}).get("render") or []
        self.include = [glob_regex(r) for r in rules if not r.startswith("!")]
        self.explicit = {r for r in rules if not r.startswith("!") and not GLOB_CHARS & set(r)}
        self.exclude = []
        for r in rules:
            if r.startswith("!"):
                r = r[1:]
                self.exclude.append(glob_regex(r + "**" if r.endswith("/") else r))

    def published(self, path: Path) -> bool:
        r = rel(path)
        if r in self.explicit:
            return True
        if any(part.startswith(("_", ".")) for part in Path(r).parts):
            return False
        if path.name == "README.md":        # Quarto skips README.md matched by a glob
            return False
        if any(x.match(r) for x in self.exclude):
            return False
        return any(x.match(r) for x in self.include)


# ------------------------------------------------------------ page sources

FRONT_MATTER = re.compile(r"\A---[ \t]*\n(.*?\n)(?:---|\.\.\.)[ \t]*\n", re.S)
META_SC = re.compile(r"\{\{<\s*meta\s+([A-Za-z0-9_.-]+)\s*>\}\}")
INCLUDE_SC = re.compile(r"^\{\{<\s*include\s+(\S+)\s*>\}\}[ \t]*$", re.M)
VIDEO_SC = re.compile(r"\{\{<\s*fmw-video\s+([A-Za-z0-9_.-]+)\s*>\}\}")
_dir_meta_cache: dict[Path, dict] = {}
_videos: dict[str, dict] | None = None


def video_link(page: Path, m: re.Match) -> str:
    """A `{{< fmw-video ID >}}` player as Word gets it from assets/fmw-video.lua: a link to the video."""
    global _videos
    if _videos is None:
        _videos = {v["id"]: v for v in json.loads((REPO / "docs/presentations/videos.json").read_text(encoding="utf-8"))}
    v = _videos.get(m.group(1))
    if v is None:
        raise BuildError(f"{rel(page)}: no video '{m.group(1)}' in docs/presentations/videos.json")
    href = f"https://www.youtube.com/watch?v={v['youtube']}" if v.get("youtube") else v["mp4"]
    return f"[Watch the video: {v['title']} ({v['minutes']} minutes)]({href})"


def split_front_matter(text: str) -> tuple[dict, str]:
    m = FRONT_MATTER.match(text)
    if not m:
        return {}, text
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        meta = {}
    return (meta if isinstance(meta, dict) else {}), text[m.end():]


def dir_metadata(d: Path) -> list[dict]:
    """_metadata.yml files from the page's folder up to the repo root, nearest first."""
    out = []
    while True:
        if d not in _dir_meta_cache:
            f = d / "_metadata.yml"
            _dir_meta_cache[d] = (yaml.safe_load(f.read_text()) or {}) if f.is_file() else {}
        out.append(_dir_meta_cache[d])
        if d == REPO or d == d.parent:
            return out
        d = d.parent


def lookup(key: str, sources: list[dict]):
    for src in sources:
        node = src
        for part in key.split("."):
            if isinstance(node, dict) and part in node:
                node = node[part]
            else:
                node = None
                break
        if node is not None and not isinstance(node, (dict, list)):
            return str(node)
    return None


def has_h1(body: str) -> bool:
    fence = None
    for line in body.splitlines():
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            fence = None if fence and m.group(1)[0] == fence[0] else (fence or m.group(1))
            continue
        if not fence and re.match(r"^# \S", line):
            return True
    return False


def prepare_page(page: Path) -> tuple[str, dict]:
    """Return the page body ready for pandoc, plus its front matter."""
    meta, body = split_front_matter(page.read_text(encoding="utf-8"))

    def include(m: re.Match) -> str:
        target = m.group(1).strip("\"'")
        inc = (REPO / target.lstrip("/")) if target.startswith("/") else (page.parent / target)
        if not inc.is_file():
            raise BuildError(f"{rel(page)}: included file not found: {target}")
        return split_front_matter(inc.read_text(encoding="utf-8"))[1]

    for _ in range(5):                  # nested includes
        body, n = INCLUDE_SC.subn(include, body)
        if not n:
            break
    sources = [meta] + dir_metadata(page.parent)

    def meta_value(m: re.Match) -> str:
        value = lookup(m.group(1), sources)
        if value is None:
            raise BuildError(f"{rel(page)}: unresolved shortcode {m.group(0)}")
        return value

    body = META_SC.sub(meta_value, body)
    body = VIDEO_SC.sub(lambda m: video_link(page, m), body)
    if "{{<" in body:
        sc = re.search(r"\{\{<.*?>\}\}", body)
        raise BuildError(f"{rel(page)}: unsupported Quarto shortcode {sc.group(0) if sc else '{{<'}")
    title = meta.get("title")
    if title and not has_h1(body):
        body = f"# {title}\n\n{body}"
    return body, meta


# ---------------------------------------------------------------- manifests

@dataclass
class Bundle:
    output: str
    title: str
    subtitle: str
    root: Path
    pages: list[Path] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)
    image_dir: Path | None = None
    toc_depth: int = 2
    path: Path | None = None             # set for a chapter file: where it is written
    notes: str = "chapter"               # or "book": every chapter's notes at the end
    book: bool = False                   # chapter opening pages, version history as an appendix
    toc: bool = True


def ordered_tree(root: Path, rules: RenderRules, cache: dict) -> list[Path]:
    """Every published .md under root: index.md and README.md first in each
    folder, then pages by front-matter `order`/`series-order` and name, then
    sub-folders in natural order."""
    files, dirs = [], []
    for p in root.iterdir():
        if p.is_dir() and not p.name.startswith((".", "_")):
            dirs.append(p)
        elif p.suffix == ".md" and rules.published(p):
            files.append(p)

    def key(p: Path):
        lead = {"index.md": 0, "README.md": 1}.get(p.name, 2)
        if p not in cache:
            cache[p] = split_front_matter(p.read_text(encoding="utf-8"))[0]
        m = cache[p]
        order = m.get("series-order", m.get("order"))
        order = order if isinstance(order, (int, float)) else float("inf")
        return (lead, order, natural_key(p.name))

    out = sorted(files, key=key)
    for d in sorted(dirs, key=lambda d: natural_key(d.name)):
        out += ordered_tree(d, rules, cache)
    return out


def load_bundles(rules: RenderRules) -> list[Bundle]:
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    defaults = cfg.get("defaults") or {}
    bundles, seen = [], set()
    fm_cache: dict = {}
    for spec in cfg["bundles"]:
        name = spec["output"]
        if name in seen:
            fail(f"bundles.yml: duplicate output {name}")
        seen.add(name)
        root = REPO / spec["root"]
        if not root.is_dir():
            warn(f"{name}: folder {spec['root']} no longer exists; bundle skipped")
            continue
        tree = None
        pages: list[Path] = []
        for entry in spec["pages"]:
            if not GLOB_CHARS & set(entry):
                p = root / entry
                if not p.is_file():
                    fail(f"bundles.yml: {name}: page not found: {rel(p)}")
                if not rules.published(p):
                    warn(f"{name}: {rel(p)} is listed but not published by the site")
                if p not in pages:
                    pages.append(p)
                continue
            if tree is None:
                tree = ordered_tree(root, rules, fm_cache)
            rx = glob_regex(entry)
            pages += [p for p in tree if rx.match(str(p.relative_to(root))) and p not in pages]
        excluded = [glob_regex(pattern) for pattern in spec.get("exclude", [])]
        pages = [p for p in pages if not any(rx.match(str(p.relative_to(root))) for rx in excluded)]
        for pattern in spec.get("warn_unlisted", []):
            for p in sorted(root.glob(pattern)):
                # An excluded page is left out on purpose, so it isn't "unlisted".
                if p not in pages and rules.published(p) and not any(rx.match(str(p.relative_to(root))) for rx in excluded):
                    warn(f"{name}: {rel(p)} matches {pattern} but is not in its manifest")
        if not pages:
            warn(f"{name}: manifest matched no published pages; bundle skipped")
            continue
        title = spec.get("title")
        if not title:
            first = pages[0]
            fm_cache.setdefault(first, split_front_matter(first.read_text(encoding="utf-8"))[0])
            title = str(fm_cache[first].get("title") or Path(name).stem)
        bundles.append(Bundle(
            output=name, title=title,
            subtitle=spec.get("subtitle", defaults.get("subtitle", "")),
            root=root, pages=pages, aliases=spec.get("aliases", []),
            image_dir=(REPO / spec["image_dir"]) if spec.get("image_dir") else None,
            toc_depth=spec.get("toc_depth", defaults.get("toc_depth", 2)),
        ))
        # Several pages in one file: laid out like a book, with the notes at the back.
        if len(pages) > 1:
            bundles[-1].book, bundles[-1].notes = True, "book"
    return bundles


def site_only_patterns() -> list[re.Pattern]:
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    return [glob_regex(g) for g in cfg.get("site_only") or []]


def published_pages(rules: RenderRules) -> list[Path]:
    pages = [p for p in (REPO / "docs").rglob("*.md") if rules.published(p)]
    pages += [p for p in REPO.glob("*.qmd") if rules.published(p)]
    return sorted(set(pages))


def uncovered_pages(rules: RenderRules, bundles: list[Bundle]) -> list[str]:
    """Published pages in no bundle and not listed as site_only in bundles.yml."""
    listed = {p for b in bundles for p in b.pages}
    site_only = site_only_patterns()
    return [rel(p) for p in published_pages(rules)
            if p not in listed and not any(rx.match(rel(p)) for rx in site_only)]


def word_index(bundles: list[Bundle]) -> str:
    """assets/word-downloads.json: page -> its chapter file and the first bundle listing it."""
    index: dict[str, dict] = {}
    for b in bundles:
        for p in b.pages:
            key = rel(p)
            if key in index:
                continue
            entry = {"page": p.with_suffix(".docx").name}
            if len(b.pages) > 1:
                entry |= {"bundle": b.output, "title": b.title}
            index[key] = entry
    return json.dumps(index, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def chapter_bundles(bundles: list[Bundle], site: Path, default_subtitle: str = "") -> list[Bundle]:
    """One single-page bundle per page the bundles contain (each page once).

    Each is written to site/<page path>.docx, where Quarto puts a page's own
    Word render and where its "Other Formats > MS Word" link points. The title
    page names the page; the subtitle names the first bundle listing it.
    """
    out, seen = [], set()
    for b in bundles:
        for p in b.pages:
            if p in seen:
                continue
            seen.add(p)
            title = str(split_front_matter(p.read_text(encoding="utf-8"))[0].get("title") or b.title)
            if b.title and b.title != title:
                subtitle = f"From {b.title}, Federal Modernization Workbook"
            else:
                subtitle = default_subtitle
            target = p.relative_to(REPO).with_suffix(".docx")
            out.append(Bundle(output=target.as_posix(), title=title, subtitle=subtitle, root=b.root,
                              pages=[p], toc_depth=b.toc_depth, path=site / target))
    return out


# ------------------------------------------------------------------- images

def walk_images(node, out: list) -> None:
    if isinstance(node, dict):
        if node.get("t") == "Image":
            _attr, inlines, (src, _title) = node["c"]
            out.append((src, bool(inlines)))
        for v in node.values():
            walk_images(v, out)
    elif isinstance(node, list):
        for v in node:
            walk_images(v, out)


def sniff(path: Path) -> str:
    head = path.read_bytes()[:512]
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return ".gif"
    if b"<svg" in head or head.lstrip().startswith(b"<?xml"):
        return ".svg"
    return path.suffix.lower()


def word_png(src: Path) -> Path | None:
    """A committed Word rendering of a generated diagram, if there is one.

    Diagrams under docs/images/**/diagrams/ ship as svg/NAME.svg (for the
    site) and png/NAME.png (2x, tagged 192 dpi, for Word). Embedding the
    committed PNG keeps the Word figures sharp and identical to the QA'd ones.
    """
    if src.suffix.lower() != ".svg" or src.parent.name != "svg":
        return None
    png = src.parent.parent / "png" / (src.stem + ".png")
    return png.resolve() if png.is_file() else None


SVG_EXT = ('<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
           '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="%s"/>'
           '</a:ext></a:extLst>')


def add_svg_vectors(docx: Path, svg_to_png: dict) -> int:
    """Give every committed-PNG diagram its SVG as a vector version Word draws at any zoom.

    pandoc embeds the committed 2x PNG (the QA'd image, and what older Word shows). This adds the
    matching SVG to the package and an svgBlip extension on the picture, which is how Word stores
    a vector image with a raster fallback. Diagrams are matched by the PNG's bytes.
    """
    by_hash = {hashlib.sha1(png.read_bytes()).hexdigest(): svg for svg, png in svg_to_png.items()}
    tmp = docx.with_suffix(".svg.tmp")
    added = 0
    with zipfile.ZipFile(docx) as zin:
        rels = zin.read("word/_rels/document.xml.rels").decode("utf-8")
        doc = zin.read("word/document.xml").decode("utf-8")
        types = zin.read("[Content_Types].xml").decode("utf-8")
        new_parts = {}
        for rid, target in re.findall(r'Id="(rId\d+)"[^>]*Target="(media/[^"]+\.png)"', rels) +                 [(b, a) for a, b in re.findall(r'Target="(media/[^"]+\.png)"[^>]*Id="(rId\d+)"', rels)]:
            svg = by_hash.get(hashlib.sha1(zin.read("word/" + target)).hexdigest())
            if not svg:
                continue
            svg_rid = rid + "svg"
            svg_target = target[:-4] + ".svg"
            new_parts["word/" + svg_target] = svg.read_bytes()
            rels = rels.replace("</Relationships>",
                                f'<Relationship Id="{svg_rid}" Type="http://schemas.openxmlformats.org/'
                                f'officeDocument/2006/relationships/image" Target="{svg_target}"/></Relationships>')
            doc, n = re.subn(rf'<a:blip r:embed="{rid}"\s*/>', f'<a:blip r:embed="{rid}">{SVG_EXT % svg_rid}</a:blip>', doc)
            added += n
        if new_parts and 'Extension="svg"' not in types:
            types = types.replace("</Types>", '<Default Extension="svg" ContentType="image/svg+xml"/></Types>')
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/_rels/document.xml.rels":
                    data = rels.encode("utf-8")
                elif item.filename == "word/document.xml":
                    data = doc.encode("utf-8")
                elif item.filename == "[Content_Types].xml":
                    data = types.encode("utf-8")
                zout.writestr(item, data)
            for name, data in new_parts.items():
                zout.writestr(name, data)
    tmp.replace(docx)
    return added


# A pixel counts as changed when a color channel moves by more than this (of 255), and
# an image keeps its original file when more than this share of its pixels changed.
COLOR_STEP, CHANGED_SHARE = 24, 0.005


def small_png(data: bytes) -> bytes:
    """The same picture with a 256-color palette, or the original where that shows or saves nothing.

    Diagrams use few colors, so a palette cuts most of them by more than half at the same
    pixel size. Transparent pixels become white, the color of the page behind them.
    """
    if Image is None:
        return data
    with Image.open(io.BytesIO(data)) as im:
        if im.format != "PNG" or im.mode == "P":
            return data
        if "A" in im.getbands() or "transparency" in im.info:
            rgba = im.convert("RGBA")
            full = Image.alpha_composite(Image.new("RGBA", im.size, "white"), rgba).convert("RGB")
        else:
            full = im.convert("RGB")
        dpi = im.info.get("dpi")
    small = full.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    red, green, blue = ImageChops.difference(full, small.convert("RGB")).split()
    worst = ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()
    if sum(worst[COLOR_STEP + 1:]) > CHANGED_SHARE * full.width * full.height:
        return data
    out = io.BytesIO()
    small.save(out, "PNG", optimize=True, **({"dpi": dpi} if dpi else {}))
    return min(data, out.getvalue(), key=len)


def shrink_images(docx: Path, done: dict[str, bytes]) -> int:
    """Swap each PNG in a Word file for its small_png. Returns the bytes saved.

    `done` holds the finished images by content hash: most appear in several files.
    """
    tmp, saved = docx.with_suffix(".img.tmp"), 0
    with zipfile.ZipFile(docx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("word/media/") and item.filename.endswith(".png"):
                key = hashlib.sha1(data).hexdigest()
                if key not in done:
                    done[key] = small_png(data)
                saved += len(data) - len(done[key])
                data = done[key]
            zout.writestr(item, data)
    tmp.replace(docx)
    return saved


EXPLICIT_ID = re.compile(r"\{#([A-Za-z][\w:.-]*)(?=[\s}])")


def unique_ids(staged: list[Path], tag: str) -> list[Path]:
    """The bundle's page files, with explicit ids made unique across pages.

    Pages written to stand alone can repeat an explicit id ({#version-history},
    {#zta-lab-1}); pandoc warns about the repeat and the build fails. A later
    page that repeats one gets a copy, next to its prepared file, where the id
    and that page's own links to it carry a -<page number> suffix. The page
    itself and its other bundles are unchanged.
    """
    seen: set[str] = set()
    out = []
    for n, path in enumerate(staged, start=1):
        text = path.read_text(encoding="utf-8")
        ids = set(EXPLICIT_ID.findall(text))
        repeated = ids & seen
        seen |= ids
        if not repeated:
            out.append(path)
            continue
        for old in sorted(repeated):
            new = f"{old}-{n}"
            text = re.sub(r"\{#" + re.escape(old) + r"(?=[\s}])", "{#" + new, text)
            text = re.sub(r"\]\(#" + re.escape(old) + r"\)", f"](#{new})", text)
            seen.add(new)
        copy = path.with_name(f"{path.stem}.{tag}{path.suffix}")
        copy.write_text(text, encoding="utf-8")
        out.append(copy)
    return out


@dataclass
class Prepared:
    staged: Path                         # prepared copy in the work folder
    images: list                         # (src, resolved Path | None, has_caption)
    listing_ids: list


class Builder:
    def __init__(self, out_dir: Path, jobs: int) -> None:
        self.out_dir = out_dir
        self.jobs = jobs
        self.pandoc = find_pandoc()
        self.work = Path(tempfile.mkdtemp(prefix="word-bundles-")).resolve()
        self.stage = self.work / "src"
        self.media = self.work / "media"
        self.media.mkdir(parents=True)
        self.prepared: dict[Path, Prepared] = {}
        self.word_ready: dict[Path, Path] = {}
        self.small_images: dict[str, bytes] = {}   # by content hash, shared by every file
        cfg_defaults = yaml.safe_load(CONFIG.read_text(encoding="utf-8")).get("defaults") or {}
        reference = cfg_defaults.get("reference_doc", "assets/reference-mslearn.docx")
        self.reference_doc = REPO / reference
        self.disclaimer = cfg_defaults.get("disclaimer", "")  # printed under the title of every bundle
        self.subtitle = cfg_defaults.get("subtitle", "")

    # Pages are prepared once and shared by every bundle that uses them.
    def prepare(self, page: Path) -> Prepared:
        body, meta = prepare_page(page)
        staged = self.stage / page.relative_to(REPO)
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text(body, encoding="utf-8")
        ast = json.loads(subprocess.run(
            self.pandoc + ["--from", "markdown", "--to", "json", str(staged)],
            check=True, capture_output=True, text=True).stdout)
        found: list = []
        walk_images(ast["blocks"], found)
        images = []
        for src, captioned in found:
            if src.startswith("data:"):
                continue
            if re.match(r"^[a-z][a-z0-9+.-]*:", src, re.I):
                raise BuildError(f"{rel(page)}: remote image not allowed in a bundle: {src}")
            path = urllib.parse.unquote(src.split("#")[0].split("?")[0])
            resolved = (REPO / path.lstrip("/")) if path.startswith("/") else (page.parent / path)
            images.append((src, resolved.resolve(), captioned))
        listing = meta.get("listing") or []
        listing = listing if isinstance(listing, list) else [listing]
        ids = [x.get("id") for x in listing if isinstance(x, dict) and x.get("id")]
        return Prepared(staged, images, ids or [])

    def prepare_all(self, pages: set[Path]) -> None:
        with cf.ThreadPoolExecutor(self.jobs) as ex:
            futures = {ex.submit(self.prepare, p): p for p in pages}
            errors = []
            for fut in cf.as_completed(futures):
                try:
                    self.prepared[futures[fut]] = fut.result()
                except BuildError as e:
                    errors.append(str(e))
        if errors:
            for e in sorted(errors):
                print(f"ERROR: {e}", file=sys.stderr)
            fail(f"{len(errors)} page(s) could not be prepared")
        missing = sorted({(rel(p), s) for p, pr in self.prepared.items()
                          for s, r, _ in pr.images if not r.is_file()})
        if missing:
            for page, src in missing:
                print(f"ERROR: missing image {src} (referenced in {page})", file=sys.stderr)
            fail(f"{len(missing)} referenced image(s) missing; no bundle built")
        # Word-ready copies of the images
        for i, src in enumerate(sorted({r for pr in self.prepared.values() for _, r, _ in pr.images})):
            kind = sniff(src)
            committed = word_png(src)
            if committed:
                dest = committed
            elif kind == ".svg":
                if not shutil.which("rsvg-convert"):
                    fail(f"{rel(src)} is SVG and rsvg-convert is not installed (apt-get install librsvg2-bin)")
                dest = self.media / f"{i:04d}-{src.stem}.png"
                subprocess.run(["rsvg-convert", "--dpi-x", "150", "--dpi-y", "150",
                                "-f", "png", "-o", str(dest), str(src)], check=True)
            elif kind != src.suffix.lower():
                dest = self.media / f"{i:04d}-{src.stem}{kind}"
                shutil.copyfile(src, dest)
            else:
                dest = src
            self.word_ready[src] = dest

    def cover_page(self, svg: Path) -> tuple[Path, Path]:
        """A staged one-image page for a book's cover, and the PNG Word shows (the SVG rides along)."""
        png = self.media / f"cover-{svg.stem}.png"
        page = self.stage / f"_cover-{svg.stem}.md"
        if not page.exists():
            if not shutil.which("rsvg-convert"):
                fail(f"{rel(svg)} is SVG and rsvg-convert is not installed (apt-get install librsvg2-bin)")
            subprocess.run(["rsvg-convert", "-w", "1920", "-f", "png", "-o", str(png), str(svg)], check=True)
            m = re.search(r"<title>([^<]*)</title>", svg.read_text(encoding="utf-8"))
            alt = f"Cover illustration: {m.group(1)}" if m else "Cover illustration"
            page.write_text(f'::: {{custom-style="{COVER_STYLE}"}}\n![{alt}]({png.as_posix()}){{width=6.5in}}\\\n:::\n',
                            encoding="utf-8")
        return page, png

    def build(self, b: Bundle) -> dict:
        t0 = time.monotonic()
        cover_svg = book_cover(b.root)
        cover = self.cover_page(cover_svg) if cover_svg else None
        refs, image_map, listing_ids = [], {}, set()
        for p in b.pages:
            pr = self.prepared[p]
            listing_ids.update(pr.listing_ids)
            for src, resolved, captioned in pr.images:
                refs.append((p, src, resolved, captioned))
                # pandoc rebases the path relative to the staged copy; the filter
                # compares in "/" form, which also covers Windows drive paths
                key = Path(os.path.normpath(os.path.join(pr.staged.parent, urllib.parse.unquote(src)))).as_posix()
                image_map[key] = str(self.word_ready[resolved])
        unique = {r for _, _, r, _ in refs}
        map_file = self.work / (b.output.replace("/", "__") + ".images.json")
        map_file.write_text(json.dumps(image_map))
        output = b.path or (self.out_dir / b.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ, BUNDLE_IMAGE_MAP=str(map_file),
                   BUNDLE_LISTING_IDS=",".join(sorted(listing_ids | {"chapters", "book-chapters"})),
                   BUNDLE_NOTES=b.notes, BUNDLE_REVISIONS="appendix" if b.book else "",
                   BUNDLE_OPENERS="page" if b.book else "")
        cmd = self.pandoc + [
            "--from", "markdown+rebase_relative_paths",
            *([str(cover[0])] if cover else []),
            *[str(f) for f in unique_ids([self.prepared[p].staged for p in b.pages],
                                         hashlib.sha1(b.output.encode()).hexdigest()[:10])],
            "--output", str(output),
            "--metadata", f"title={b.title}",
            *(["--metadata", f"subtitle={b.subtitle}"] if b.subtitle else []),
            *(["--metadata", f"abstract={self.disclaimer}"] if self.disclaimer else []),
            *(["--toc", f"--toc-depth={b.toc_depth}"] if b.toc else []),
            "--lua-filter", str(FILTER),
            "--lua-filter", str(TABLES),
            "--reference-doc", str(self.reference_doc),
            "--resource-path", str(REPO),
            "--fail-if-warnings",
        ]
        res = subprocess.run(cmd, cwd=self.work, env=env, capture_output=True, text=True)
        if res.returncode != 0:
            raise BuildError(f"{b.output}: pandoc failed (exit {res.returncode})\n{res.stderr}")
        rewrite(output, lambda name, text: tidy_pages(tidy_tables(text)) if name == "word/document.xml" else text)
        if b.book:
            book_layout(output)
        if b.toc and not fill_toc(output, b.toc_depth):
            raise BuildError(f"{b.output}: table of contents has no entries")
        if cover and not place_cover(output):
            raise BuildError(f"{b.output}: the cover illustration isn't above the title")
        add_svg_vectors(output, {**{r: word_png(r) for r in unique if word_png(r)},
                                 **({cover_svg: cover[1]} if cover else {})})
        shrink_images(output, self.small_images)
        with zipfile.ZipFile(output) as z:
            media = [n for n in z.namelist() if n.startswith("word/media/")]
            doc = z.read("word/document.xml").decode("utf-8")
        placements = len(re.findall(r"<a:blip r:embed=", doc))
        captions = len(re.findall(r'w:pStyle w:val="ImageCaption"', doc))
        if len(media) < len(unique) or placements < len(refs):
            raise BuildError(f"{b.output}: only {len(media)} of {len(unique)} images embedded "
                             f"({placements} of {len(refs)} placements)")
        for alias in b.aliases:
            shutil.copyfile(output, self.out_dir / alias)
        unused = []
        if b.image_dir and b.image_dir.is_dir():
            used = unique | {word_png(r) for r in unique}
            unused = sorted(rel(p) for p in b.image_dir.rglob("*")
                            if p.is_file() and p.suffix.lower() in IMAGE_EXTS and p.resolve() not in used)
        return dict(output=b.output, aliases=b.aliases, pages=len(b.pages), refs=len(refs),
                    unique=len(unique), media=len(media), placements=placements,
                    captions=captions, uncaptioned=sum(1 for r in refs if not r[3]),
                    size=output.stat().st_size, seconds=time.monotonic() - t0,
                    unused=unused, image_dir=rel(b.image_dir) if b.image_dir else None)


# ------------------------------------------------------ download link check

DOWNLOAD_LINK = re.compile(r"\]\(<?((?:\.\./)*downloads/([^)>]+?\.docx))>?\)")
BARE_BUNDLE = re.compile(r"\[`?([^\]`\n]+?[Bb]undle\.docx)`?\](?![(\[:])")


def check_download_links(rules: RenderRules, out_dir: Path) -> list[str]:
    problems = []
    pages = [p for p in (REPO / "docs").rglob("*.md") if rules.published(p)]
    pages += [p for p in REPO.glob("*.qmd")]
    for page in pages:
        text = page.read_text(encoding="utf-8")
        for m in DOWNLOAD_LINK.finditer(text):
            target, name = m.group(1), urllib.parse.unquote(m.group(2))
            depth = len(page.relative_to(REPO).parts) - 1
            if not target.startswith("../" * depth + "downloads/") or target.startswith("../" * (depth + 1)):
                problems.append(f"{rel(page)}: link {target} does not point at the site's downloads/ folder")
            elif not (out_dir / name).is_file():
                problems.append(f"{rel(page)}: links to downloads/{name}, which no bundle builds")
        for m in BARE_BUNDLE.finditer(text):
            problems.append(f"{rel(page)}: [{m.group(1)}] is plain text, not a download link")
    return problems


# --------------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output folder (default _site/downloads)")
    ap.add_argument("--notes", choices=("book", "chapter"),
                    help="where a file's notes go: all at the end, or after each chapter (a whole book's default is book)")
    ap.add_argument("--no-toc", action="store_true", help="leave out the table of contents")
    ap.add_argument("--only", nargs="+", metavar="NAME", help="build only these bundles (output file names)")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--list", action="store_true", help="print each manifest and exit")
    ap.add_argument("--no-link-check", action="store_true", help="skip the download-link check")
    ap.add_argument("--word-index", action="store_true",
                    help=f"rewrite {WORD_INDEX.relative_to(REPO).as_posix()} (the pages' Download (Word) links) and exit")
    ap.add_argument("--chapters", type=Path, metavar="SITE",
                    help="also build one Word file per bundled page at SITE/<page path>.docx "
                         "(the page's 'Other Formats > MS Word' file)")
    args = ap.parse_args()
    started = time.monotonic()
    rules = RenderRules()
    bundles = load_bundles(rules)
    for page in uncovered_pages(rules, bundles):
        warn(f"{page} is published but in no bundle and not site_only in bundles.yml: it has no built Word file")
    if args.word_index:
        WORD_INDEX.write_text(word_index(bundles), encoding="utf-8", newline="\n")
        log(f"Wrote {rel(WORD_INDEX)}")
        return
    if args.only:
        unknown = set(args.only) - {b.output for b in bundles}
        if unknown:
            fail("unknown bundle(s): " + ", ".join(sorted(unknown)))
        bundles = [b for b in bundles if b.output in args.only]
    for b in bundles:
        b.notes, b.toc = args.notes or b.notes, b.toc and not args.no_toc
    if args.list:
        for b in bundles:
            log(f"{b.output}  ({len(b.pages)} pages) — {b.title}")
            for p in b.pages:
                log(f"    {rel(p)}")
        return

    out_dir = args.out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    builder = Builder(out_dir, args.jobs)
    builder.prepare_all({p for b in bundles for p in b.pages})
    log(f"Prepared {len(builder.prepared)} pages and {len(builder.word_ready)} images "
        f"in {time.monotonic() - started:.1f}s")
    chapters = chapter_bundles(bundles, args.chapters.resolve(), builder.subtitle) if args.chapters else []
    # Book covers are drawn once, here, before the builds run in parallel.
    for svg in sorted({c for c in (book_cover(b.root) for b in bundles + chapters) if c}):
        builder.cover_page(svg)

    results, chapter_results, errors = [], [], []
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        futures = [ex.submit(builder.build, b) for b in bundles]
        chapter_futures = [ex.submit(builder.build, c) for c in chapters]
        for fut in futures + chapter_futures:
            try:
                (results if fut in futures else chapter_results).append(fut.result())
            except BuildError as e:
                errors.append(str(e))
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        fail(f"{len(errors)} bundle(s) failed")

    log("")
    log(f"{'Bundle':58} {'pages':>5} {'img refs':>8} {'unique':>6} {'embedded':>8} {'missing':>7} {'MB':>6} {'sec':>5}")
    for r in results:
        log(f"{r['output']:58} {r['pages']:5} {r['refs']:8} {r['unique']:6} {r['media']:8} {0:7} "
            f"{r['size'] / 1e6:6.1f} {r['seconds']:5.1f}")
        for a in r["aliases"]:
            log(f"  also published as {a}")
        if r["uncaptioned"]:
            log(f"  note: {r['uncaptioned']} image(s) have no alt text, so no caption")
        if r["unused"]:
            log(f"  {len(r['unused'])} image(s) in {r['image_dir']}/ are not used by this bundle:")
            for u in r["unused"]:
                log(f"    {u}")
    if chapter_results:
        slowest = max(chapter_results, key=lambda r: r["seconds"])
        log(f"Chapter files: {len(chapter_results)} under {rel(args.chapters.resolve())}/, "
            f"{sum(r['refs'] for r in chapter_results)} image placements, "
            f"{sum(r['size'] for r in chapter_results) / 1e6:.1f} MB; "
            f"slowest {slowest['output']} ({slowest['seconds']:.1f}s)")
    if Image is None:
        log("WARNING: Pillow isn't installed, so the images are at full size and the Word files are larger")
    log(f"Built {len(results)} bundles ({sum(len(r['aliases']) for r in results)} aliases) "
        f"in {time.monotonic() - started:.1f}s")

    if not args.no_link_check and not args.only:
        problems = check_download_links(rules, out_dir)
        if problems:
            for p in problems:
                print(f"ERROR: {p}", file=sys.stderr)
            fail(f"{len(problems)} download link(s) do not resolve to a built bundle")
        log("Download links: every downloads/*.docx link on a published page resolves to a built file")
    shutil.rmtree(builder.work, ignore_errors=True)


if __name__ == "__main__":
    main()
