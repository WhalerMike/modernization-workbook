"""Build msa-decision-paper.docx from msa-decision-paper.html.

The HTML page is the source. This script draws each inline SVG figure as a PNG
(light colors, white background) into figures/, rewrites the page into plain
HTML that pandoc reads well, and runs pandoc with reference.docx for the styles.
It writes msa-decision-paper.docx here and copies it to
docs/books/guides/files/MSA_Change_Decision_Paper.docx, the copy the site serves.

Needs: Python 3.10 or later, cairosvg (pip install cairosvg), and pandoc on PATH
(Quarto ships one). Run from anywhere:

    python build_decision_paper.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cairosvg

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "msa-decision-paper.html"
OUTPUT = HERE / "msa-decision-paper.docx"
# The same file, served on its own from the site's Downloads page.
SITE_COPY = HERE.parents[2] / "docs" / "books" / "guides" / "files" / "MSA_Change_Decision_Paper.docx"
REFERENCE = HERE / "reference.docx"
# The workbook's Word table layout: balanced column widths, whole words, smaller type and landscape
# pages for large tables, clean captions. The Table, Table Small and Table Caption styles in
# reference.docx are copied from assets/reference-mslearn.docx: a bold header row on a pale band,
# alternating grey rows, and rows that don't split across pages.
TABLE_FILTER = HERE.parents[2] / "assets" / "landscape.lua"
FIGURES = HERE / "figures"

# The page's light-theme colors, so the figures read the same in Word.
COLORS = {
    "bg": "#f6f7f9", "panel": "#ffffff", "ink": "#18202b", "muted": "#566273", "line": "#d5dbe3",
    "accent": "#1f5fa8", "accent-soft": "#e4eef9", "risk": "#b4321f", "risk-soft": "#fbe9e5",
    "t0": "#5b3fa0", "t0-soft": "#efe9fa", "ok": "#2c7a4b", "ok-soft": "#e3f3e8",
}
C = COLORS
SVG_STYLE = f"""text{{font-family:Segoe UI,Arial,sans-serif;fill:{C['ink']}}}
.mono{{font-family:Consolas,Courier New,monospace}}.small{{font-size:12.5px;fill:{C['muted']}}}.lbl{{font-size:14px}}
.ttl{{font-family:Segoe UI Semibold,Segoe UI,Arial,sans-serif;font-size:16px;font-weight:600}}
.box{{fill:{C['panel']};stroke:{C['line']};stroke-width:1.5}}.q{{fill:{C['accent-soft']};stroke:{C['accent']};stroke-width:1.5}}
.t0{{fill:{C['t0-soft']};stroke:{C['t0']};stroke-width:1.5}}.riskbox{{fill:{C['risk-soft']};stroke:{C['risk']};stroke-width:1.5}}
.okbox{{fill:{C['ok-soft']};stroke:{C['ok']};stroke-width:1.5}}.ou{{fill:none;stroke:{C['muted']};stroke-width:1.2;stroke-dasharray:5 4}}
.edge{{fill:none;stroke:{C['muted']};stroke-width:1.6}}.edge-a{{fill:none;stroke:{C['accent']};stroke-width:2}}
.edge-r{{fill:none;stroke:{C['risk']};stroke-width:2.2}}.edge-x{{fill:none;stroke:{C['muted']};stroke-width:1.6;stroke-dasharray:4 4}}
.ah{{fill:{C['muted']}}}.ah-a{{fill:{C['accent']}}}.ah-r{{fill:{C['risk']}}}
.t-risk{{fill:{C['risk']};font-weight:600}}.t-acc{{fill:{C['accent']};font-weight:500}}.t-t0{{fill:{C['t0']};font-weight:600}}.t-ok{{fill:{C['ok']};font-weight:600}}
.yes,.no{{font-family:Consolas,monospace;font-size:12px;font-weight:600}}.yes{{fill:{C['t0']}}}.no{{fill:{C['accent']}}}"""


def draw_figures(html: str) -> list[Path]:
    FIGURES.mkdir(exist_ok=True)
    paths = []
    for i, svg in enumerate(re.findall(r"<svg[\s\S]*?</svg>", html), start=1):
        if "xmlns=" not in svg:
            svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        svg = re.sub(r"(<svg[^>]*>)", lambda m: m.group(1) + f'<style>{SVG_STYLE}</style><rect width="100%" height="100%" fill="#ffffff"/>', svg, count=1)
        out = FIGURES / f"figure-{i}.png"
        cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(out), scale=2.25)
        paths.append(out)
    return paths


def for_pandoc(html: str, figures: list[Path]) -> str:
    body = html[html.index("<body>") + len("<body>"):html.index("</body>")]
    figs = iter(figures)
    body = re.sub(r'<div class="diagram">\s*<svg[\s\S]*?</svg>\s*</div>|<svg[\s\S]*?</svg>',
                  lambda m: f'<img src="{next(figs).as_posix()}" style="width:6.5in" alt="Figure">', body)
    body = re.sub(r"<figcaption>([\s\S]*?)</figcaption>", r"<p><em>\1</em></p>", body)
    # A <figure> becomes a two-column table in Word, the picture squeezed beside its caption;
    # unwrapped, the picture takes the page width and its caption follows underneath.
    body = re.sub(r"</?figure[^>]*>", "", body)
    body = re.sub(r'<div class="(?:eyebrow|num)">([\s\S]*?)</div>', r"<p><strong>\1</strong></p>", body)
    # A source's kind is a separate label on the page; in Word it follows the link in brackets.
    body = re.sub(r'<span class="kind">([\s\S]*?)</span>', r" (\1)", body)
    body = re.sub(r"<dt>([\s\S]*?)</dt>", r"<dt><strong>\1</strong></dt>", body)
    body = re.sub(r'<span class="rec">([\s\S]*?)</span>', lambda m: f"<strong>[{m.group(1).strip()}]</strong> ", body)
    body = re.sub(r'<span class="fill">([\s\S]*?)</span>', r"\1", body)
    body = re.sub(r'<div class="meta">([\s\S]*?)</div>',
                  lambda m: "<p>" + " · ".join(re.findall(r"<span>([\s\S]*?)</span>", m.group(1))) + "</p>", body)
    body = re.sub(r"<caption[^>]*>([\s\S]*?)</caption>", r"<caption>\1</caption>", body)
    return f'<html><head><meta charset="utf-8"></head><body>{body}</body></html>'


def main() -> int:
    if shutil.which("pandoc") is None:
        print("pandoc is not on PATH", file=sys.stderr)
        return 1
    html = SOURCE.read_text(encoding="utf-8")
    figures = draw_figures(html)
    with tempfile.TemporaryDirectory() as tmp:
        prepared = Path(tmp) / "paper.html"
        prepared.write_text(for_pandoc(html, [f.relative_to(HERE) for f in figures]), encoding="utf-8")
        subprocess.run(["pandoc", str(prepared), "-f", "html", "-t", "docx", "--reference-doc", str(REFERENCE),
                        "--resource-path", str(HERE), "--metadata", "pagetitle=MSA Change Decision Paper",
                        "--metadata", "title=", "--lua-filter", str(TABLE_FILTER), "-o", str(OUTPUT)], check=True)
    if SITE_COPY.parent.is_dir():
        shutil.copyfile(OUTPUT, SITE_COPY)
    print(f"{OUTPUT.name}: {len(figures)} figures, {OUTPUT.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
