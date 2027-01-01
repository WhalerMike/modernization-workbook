#!/usr/bin/env python3
"""Build PNGs from the governed SVG masters, and check the masters.

An illustrated figure has one source: its master, docs/images/diagrams/<series>/masters/<name>.svg. Every PNG is
built from it, so a correction is made once, in the master. That includes its point images: close-ups that each make
one point, recorded in the master and built beside the whole figure as art/<name>--<point>.png. (The box-and-arrow diagrams with a src/ file are a
different kind: render.py builds those.)

    python scripts/diagrams/build_art.py                         # build art/ for every approved master
    python scripts/diagrams/build_art.py b09-network             # one series, or one master by its path
    python scripts/diagrams/build_art.py --out DIR --drafts      # preview drafts somewhere else, never in art/
    python scripts/diagrams/build_art.py --width 3840 --out DIR MASTER.svg
    python scripts/diagrams/build_art.py --layer what-it-does --out DIR MASTER.svg    # one panel on its own
    python scripts/diagrams/build_art.py --layers MASTER.svg     # list the panels
    python scripts/diagrams/build_art.py --check                 # exit 1 on a master that breaks a rule

A PNG records the SHA-256 of the master it came from, so --check can tell when a master has changed since.
The rules are in docs/images/diagrams/README.md. Building needs rsvg-convert, Pillow and the master's font (Open Sans or Inter Tight);
--check needs only Python, and also measures the text when Pillow and the font are there.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ROOT / "docs" / "images" / "diagrams"
SVG = "{http://www.w3.org/2000/svg}"
FMW = "{https://whalermike.github.io/modernization-workbook/ns/figure}"
XLINK = "{http://www.w3.org/1999/xlink}href"
KEY = "FMW master SHA-256"
STATUS = ("draft", "approved")
FONTS = ("Open Sans", "Inter Tight")      # a master names one of these first in its font-family
MIN_SIZE = 10.0       # on a 1,536-wide figure; the packet and icon labels are the smallest text
BANNED = ("image", "foreignObject", "script", "style", "filter", "use", "symbol", "marker", "animate")


def masters(args: list[str]) -> list[Path]:
    if not args:
        return sorted(SERIES.glob("*/masters/*.svg"))
    out = []
    for a in args:
        found = [Path(a).resolve()] if a.endswith(".svg") else sorted((SERIES / a / "masters").glob("*.svg"))
        if not found or not found[0].exists():
            sys.exit(f"no master at {a}")
        out += found
    return out


def digest(master: Path) -> str:
    """The same on every computer: git may check a text file out with Windows line endings."""
    return hashlib.sha256(master.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def art(master: Path) -> Path:
    return master.parent.parent / "art" / f"{master.stem}.png"


def points(root: ET.Element) -> list[ET.Element]:
    return list(root.iter(FMW + "point"))


def point_art(master: Path, point: ET.Element) -> Path:
    return art(master).with_name(f"{master.stem}--{point.get('id')}.png")


def view(point: ET.Element) -> list[float]:
    """The part of the master a point image shows: x, y, width, height."""
    try:
        box = [float(v) for v in point.get("view", "").split()]
    except ValueError:
        return []
    return box if len(box) == 4 and min(box[2:]) > 0 else []


def cut(master: Path, point: ET.Element, out: Path) -> None:
    """Write a copy of the master that shows only the point's view, without the shapes it hides."""
    tree = ET.parse(master)
    root = tree.getroot()
    hide = point.get("hide", "").split()
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get("id") in hide:
                parent.remove(child)
    x, y, w, h = view(point)
    root.set("viewBox", f"{x:g} {y:g} {w:g} {h:g}")
    root.set("width", f"{w:g}")
    root.set("height", f"{h:g}")
    tree.write(out)


def record(root: ET.Element, name: str) -> list[str]:
    return [(e.text or "").strip() for e in root.iter(FMW + name)]


def recorded_digest(png: Path) -> str | None:
    data, at = png.read_bytes(), 8
    while at + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        body = data[at + 8:at + 8 + size]
        if kind == b"tEXt" and body.startswith(KEY.encode() + b"\0"):
            return body.split(b"\0", 1)[1].decode()
        at += 12 + size
    return None


def layers(root: ET.Element) -> list[str]:
    return [g.get("id", "") for g in root.findall(SVG + "g")]


def build(master: Path, out: Path, width: int, layer: str | None, point: ET.Element | None = None) -> None:
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo

    font = font_of(master)
    if font not in subprocess.run(["fc-match", font], capture_output=True, text=True).stdout:
        sys.exit(f"install the {font} font first: another font changes every line length")
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.png"
        cmd = ["rsvg-convert", "--keep-aspect-ratio", "-w", str(width), "-b", "white", "-o", str(raw)]
        if layer:
            if layer not in layers(ET.parse(master).getroot()):
                sys.exit(f"{master.name} has no layer {layer}; it has: {', '.join(layers(ET.parse(master).getroot()))}")
            cmd += ["--export-id", layer]
        source = master
        if point is not None:
            source = Path(tmp) / "point.svg"
            cut(master, point, source)
        subprocess.run([*cmd, str(source)], check=True)
        info = PngInfo()
        info.add_text(KEY, digest(master))
        out.parent.mkdir(parents=True, exist_ok=True)
        # Full color: a 256-color palette is smaller, but it visibly recolors vendors' icons.
        Image.open(raw).convert("RGB").save(out, optimize=True, pnginfo=info)


def font_of(master: Path) -> str:
    """The font a master's text is set in: one of FONTS."""
    found = re.search(r'font-family="([^",]+)', master.read_text(encoding="utf-8"))
    return found.group(1) if found and found.group(1) in FONTS else FONTS[0]


def measurer(font: str = "Open Sans"):
    """A function giving a text's width, or None when this computer can't measure the font."""
    try:
        from PIL import ImageFont
        fonts = {}

        def load(weight: int):
            style = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}.get(weight, "Regular")
            found = subprocess.run(["fc-match", "-f", "%{family}|%{file}", f"{font}:style={style}"],
                                   capture_output=True, text=True).stdout
            family, _, path = found.partition("|")
            if font not in family.split(",") or "Italic" in path:
                return None
            f = ImageFont.truetype(path, 100)
            if "[" in path:                                   # one file for every weight
                order = [a["name"] for a in f.get_variation_axes()]
                f.set_variation_by_axes([weight if n in (b"Weight", "Weight") else 100 for n in order])
            return f

        def width(text: str, size: float, weight: int) -> float:
            if weight not in fonts:
                fonts[weight] = load(weight) or fonts[400]
            return fonts[weight].getlength(text) * size / 100

        fonts[400] = load(400)
        return width if fonts[400] else None
    except (ImportError, OSError, KeyError):
        return None


def lines(root: ET.Element):
    """Every line of text: its words, position, size, weight and anchor."""
    for t in root.iter(SVG + "text"):
        size, weight, anchor = float(t.get("font-size", 0)), int(t.get("font-weight", 400)), t.get("text-anchor", "start")
        spans = t.findall(SVG + "tspan")
        if spans and not any(s.get("x") for s in spans):      # one line in several weights: measure it whole, at the boldest
            yield ("".join(s.text or "" for s in spans), float(t.get("x", 0)), float(t.get("y", 0)), size,
                   max(int(s.get("font-weight", weight)) for s in spans), anchor)
            continue
        for s in spans or [t]:
            yield (s.text or "", float(s.get("x", t.get("x", 0))), float(s.get("y", t.get("y", 0))), size,
                   int(s.get("font-weight", weight)), anchor)


def page_of(root: ET.Element) -> str:
    """The text of the page the figure belongs to, or nothing when it is on no page yet."""
    page = ROOT / (record(root, "used-in") or [""])[0].split(" ")[0]
    return page.read_text(encoding="utf-8") if page.suffix == ".md" and page.is_file() else ""


def point_problems(master: Path, root: ET.Element, status: str, text: list, width=None) -> list[str]:
    bad, seen, page = [], set(), page_of(root)
    ids = {e.get("id") for e in root.iter() if e.get("id")}
    frame = [float(v) for v in (root.get("viewBox") or "0 0 0 0").split()]
    for pt in points(root):
        name, caption = pt.get("id", ""), (pt.text or "").strip()
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or name in seen:
            bad.append(f"point id {name!r} must be its own lowercase-with-hyphens name")
        seen.add(name)
        if not caption.endswith(".") or len(caption.split()) < 5:
            bad.append(f"point {name}: its text is the caption, one full sentence that states the point")
        for i in pt.get("hide", "").split():
            if i not in ids:
                bad.append(f"point {name} hides {i}, which isn't in the master")
        box = view(pt)
        if not box:
            bad.append(f'point {name}: view must be "x y width height"')
            continue
        x, y, w, h = box
        if x < frame[0] or y < frame[1] or x + w > frame[0] + frame[2] or y + h > frame[1] + frame[3]:
            bad.append(f"point {name}: its view reaches outside the figure")
        for words, tx, ty, size, weight, anchor in text if width else []:
            tw = width(words, size, weight)
            left, top = tx - tw * {"start": 0, "middle": .5, "end": 1}[anchor], ty - size * .75
            touches = left < x + w and left + tw > x and top < y + h and ty + size * .2 > y
            if words.strip() and touches and not (left >= x and left + tw <= x + w and top >= y and ty + size * .2 <= y + h):
                bad.append(f"point {name}: its edge cuts through {words!r}")
        png = point_art(master, pt)
        if status == "approved" and not png.exists():
            bad.append(f"{png.name} isn't built: run build_art.py")
        elif status == "approved" and recorded_digest(png) != digest(master):
            bad.append(f"{png.name} was built from another version of the master: run build_art.py")
        if f"/{png.name})" in page and not re.search(re.escape(f"![{caption}](") + r"[^)\s]*/" + re.escape(png.name), page):
            bad.append(f"point {name}: the page's caption isn't the one in the master")
    for png in art(master).parent.glob(f"{master.stem}--*.png"):
        if png.stem.split("--", 1)[1] not in seen:
            bad.append(f"{png.name} has no point in the master: delete it or record it")
    return bad


def problems(master: Path, width=None) -> list[str]:
    try:
        root = ET.parse(master).getroot()
    except ET.ParseError as e:
        return [f"not well-formed XML: {e}"]
    bad = []
    name = f"{master.parent.parent.name}/{master.stem}"
    if record(root, "id") != [name]:
        bad.append(f"fmw:id must be {name}")
    status = (record(root, "status") or [""])[0]
    if status not in STATUS:
        bad.append("fmw:status must be draft or approved")
    if not re.fullmatch(r"[1-9]\d*", (record(root, "version") or [""])[0]):
        bad.append("fmw:version must be a whole number")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", (record(root, "updated") or [""])[0]):
        bad.append("fmw:updated must be a date, YYYY-MM-DD")
    for field in ("used-in", "source"):
        if not any(record(root, field)):
            bad.append(f"no fmw:{field}")
    for ref in record(root, "used-in") + record(root, "source"):
        path = ref.split(" ")[0]
        if path.startswith("docs/") and not (ROOT / path).exists():
            bad.append(f"{path} doesn't exist")
    if status == "approved" and not any(record(root, "approved-by")):
        bad.append("an approved master names who approved it in fmw:approved-by")
    if not (root.findtext(SVG + "title") or "").strip():
        bad.append("no <title>")
    if len((root.findtext(SVG + "desc") or "").strip()) < 80:
        bad.append("<desc> must describe the figure for someone who can't see it")
    if not root.get("viewBox"):
        bad.append("no viewBox")
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        bad.append(f"id {i} is used more than once")
    if len(layers(root)) < 3 or not all(layers(root)):
        bad.append("every panel needs its own named layer (a top-level <g id>)")
    for e in root.iter():
        tag = e.tag.split("}")[-1] if isinstance(e.tag, str) else ""
        if tag in BANNED:
            bad.append(f"<{tag}> isn't allowed: a master is plain shapes and live text")
        for ref in (e.get(XLINK), e.get("href")):
            if ref and not ref.startswith("#"):
                bad.append(f"refers to something outside the file: {ref[:60]}")
    text = list(lines(root))
    if len(text) < 5:
        bad.append("no live text: lettering must stay text, not outlines")
    frame = [float(v) for v in (root.get("viewBox") or "0 0 0 0").split()]
    for words, x, y, size, weight, anchor in text:
        if size * 1536 / (frame[2] or 1536) < MIN_SIZE and words.strip():
            bad.append(f"text smaller than {MIN_SIZE:g}: {words!r}")
        if width:
            w = width(words, size, weight)
            left = x - w * {"start": 0, "middle": .5, "end": 1}[anchor]
            # The smallest card around the start of the line has to hold the whole line.
            home = [r for r in rects(root) if r[0] - 1 <= left + 1 <= r[0] + r[2] and r[1] <= y - size * .3 <= r[1] + r[3]]
            if home:
                r = min(home, key=lambda r: r[2] * r[3])
                if left + w > r[0] + r[2] + 1:
                    bad.append(f"runs {left + w - r[0] - r[2]:.0f} past its box: {words!r}")
    bad += icon_problems(root)
    png = art(master)
    if status == "approved" and not png.exists():
        bad.append(f"approved, but {png.name} isn't built: run build_art.py")
    elif status == "approved" and recorded_digest(png) != digest(master):
        bad.append(f"{png.name} was built from another version of the master: run build_art.py")
    return bad + point_problems(master, root, status, text, width)


def icon_problems(root: ET.Element) -> list[str]:
    """Each icon tagged data-fmw-icon has to match its file in assets/figure-icons/, shape for shape."""
    def shapes(e: ET.Element) -> list[tuple]:
        return [(c.tag.split("}")[-1], " ".join((c.get("d") or c.get("points") or "").split()))
                for c in e.iter() if isinstance(c.tag, str) and c.tag.split("}")[-1] in ("path", "polygon")]
    bad = []
    for e in root.iter():
        name = e.get("data-fmw-icon")
        if not name:
            continue
        file = ROOT / "assets" / "figure-icons" / name
        if not file.exists():
            bad.append(f"icon {name} isn't in assets/figure-icons/")
        elif hashlib.sha256(file.read_bytes()).hexdigest() != e.get("data-fmw-icon-sha256"):
            bad.append(f"icon {name} has changed since it was placed")
        elif shapes(ET.parse(file).getroot()) != shapes(e):
            bad.append(f"icon {name} was altered: resize it, but keep Microsoft's shapes")
    return bad


def rects(root: ET.Element) -> list[tuple]:
    return [tuple(float(r.get(k, 0)) for k in ("x", "y", "width", "height")) for r in root.iter(SVG + "rect")
            if float(r.get("width", 0)) > 60]


def check(paths: list[Path]) -> int:
    widths, total = {font: measurer(font) for font in FONTS}, 0
    for m in paths:
        found = problems(m, widths[font_of(m)])
        total += len(found)
        for p in found:
            print(f"{m.relative_to(ROOT) if m.is_relative_to(ROOT) else m}: {p}")
    icons = ROOT / "assets" / "icons" / "icon.py"      # the shared icon library's own check, when it is here
    if icons.exists() and paths:
        with_icons = [str(m) for m in paths if "data-icon-id" in m.read_text(encoding="utf-8")]
        if with_icons:
            total += subprocess.run([sys.executable, str(icons), "check", *with_icons]).returncode != 0
    missing = [font for font in FONTS if not widths[font]]
    print(f"{len(paths)} master(s) checked"
          f"{f' (text not measured in {chr(44).join(missing)}: not installed here)' if missing else ''}: {total} problem(s)")
    return 1 if total else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Build PNGs from the governed SVG masters, and check them.")
    ap.add_argument("targets", nargs="*", help="series folders or master files (default: all)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--layers", action="store_true", help="list each master's layers and point images")
    ap.add_argument("--layer", help="build one layer (panel) only; needs --out")
    ap.add_argument("--drafts", action="store_true", help="build drafts too; needs --out")
    ap.add_argument("--out", type=Path, help="write here instead of the series' art/ folder")
    ap.add_argument("--width", type=int, help="pixels wide (default: 1536 in art/, 3072 elsewhere; point images 1200 and 2400)")
    a = ap.parse_args(argv)
    paths = masters(a.targets)
    if a.check:
        return check(paths)
    if a.layers:
        for m in paths:
            root = ET.parse(m).getroot()
            print(m.name, *("  " + x for x in layers(root)), *(f"  point: {p.get('id')}" for p in points(root)), sep="\n")
        return 0
    if (a.layer or a.drafts) and not a.out:
        ap.error("--layer and --drafts need --out: art/ holds whole, approved figures only")
    for m in paths:
        if record(ET.parse(m).getroot(), "status") != ["approved"] and not a.drafts:
            print(f"{m.stem}: draft, not built")
            continue
        out = a.out / f"{m.stem}{'-' + a.layer if a.layer else ''}.png" if a.out else art(m)
        build(m, out, a.width or (3072 if a.out else 1536), a.layer)
        print(f"{out}: {out.stat().st_size // 1024} KB")
        for pt in [] if a.layer else points(ET.parse(m).getroot()):
            small = (a.out or art(m).parent) / point_art(m, pt).name
            build(m, small, a.width or (2400 if a.out else 1200), None, pt)
            print(f"{small}: {small.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
