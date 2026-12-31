#!/usr/bin/env python3
"""Build PNGs from the governed SVG masters, and check the masters.

An illustrated figure has one source: its master, docs/images/diagrams/<series>/masters/<name>.svg. Every PNG is
built from it, so a correction is made once, in the master. (The box-and-arrow diagrams with a src/ file are a
different kind: render.py builds those.)

    python scripts/diagrams/build_art.py                         # build art/<name>.png for every approved master
    python scripts/diagrams/build_art.py b09-network             # one series, or one master by its path
    python scripts/diagrams/build_art.py --out DIR --drafts      # preview drafts somewhere else, never in art/
    python scripts/diagrams/build_art.py --width 3840 --out DIR MASTER.svg
    python scripts/diagrams/build_art.py --layer what-it-does --out DIR MASTER.svg    # one panel on its own
    python scripts/diagrams/build_art.py --layers MASTER.svg     # list the panels
    python scripts/diagrams/build_art.py --check                 # exit 1 on a master that breaks a rule

A PNG records the SHA-256 of the master it came from, so --check can tell when a master has changed since.
The rules are in docs/images/diagrams/README.md. Building needs rsvg-convert, Pillow and the Open Sans font;
--check needs only Python, and also measures the text when Pillow and Open Sans are there.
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
FONT = "Open Sans"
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


def build(master: Path, out: Path, width: int, layer: str | None) -> None:
    from PIL import Image
    from PIL.PngImagePlugin import PngInfo

    if FONT not in subprocess.run(["fc-match", FONT], capture_output=True, text=True).stdout:
        sys.exit(f"install the {FONT} font first: another font changes every line length")
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.png"
        cmd = ["rsvg-convert", "--keep-aspect-ratio", "-w", str(width), "-b", "white", "-o", str(raw)]
        if layer:
            if layer not in layers(ET.parse(master).getroot()):
                sys.exit(f"{master.name} has no layer {layer}; it has: {', '.join(layers(ET.parse(master).getroot()))}")
            cmd += ["--export-id", layer]
        subprocess.run([*cmd, str(master)], check=True)
        info = PngInfo()
        info.add_text(KEY, digest(master))
        out.parent.mkdir(parents=True, exist_ok=True)
        # Full color: a 256-color palette is smaller, but it visibly recolors vendors' icons.
        Image.open(raw).convert("RGB").save(out, optimize=True, pnginfo=info)


def measurer():
    """A function giving a text's width, or None when this computer can't measure Open Sans."""
    try:
        from PIL import ImageFont
        path = subprocess.run(["fc-match", "-f", "%{file}", f"{FONT}:style=Regular"], capture_output=True, text=True).stdout
        if "OpenSans" not in path or "Italic" in path:
            return None
        fonts = {}

        def width(text: str, size: float, weight: int) -> float:
            if weight not in fonts:
                f = ImageFont.truetype(path, 100)
                order = [a["name"] for a in f.get_variation_axes()]
                f.set_variation_by_axes([weight if n in (b"Weight", "Weight") else 100 for n in order])
                fonts[weight] = f
            return fonts[weight].getlength(text) * size / 100
        return width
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
    png = art(master)
    if status == "approved" and not png.exists():
        bad.append(f"approved, but {png.name} isn't built: run build_art.py")
    elif status == "approved" and recorded_digest(png) != digest(master):
        bad.append(f"{png.name} was built from another version of the master: run build_art.py")
    return bad


def rects(root: ET.Element) -> list[tuple]:
    return [tuple(float(r.get(k, 0)) for k in ("x", "y", "width", "height")) for r in root.iter(SVG + "rect")
            if float(r.get("width", 0)) > 60]


def check(paths: list[Path]) -> int:
    width, total = measurer(), 0
    for m in paths:
        found = problems(m, width)
        total += len(found)
        for p in found:
            print(f"{m.relative_to(ROOT) if m.is_relative_to(ROOT) else m}: {p}")
    icons = ROOT / "assets" / "icons" / "icon.py"      # the shared icon library's own check, when it is here
    if icons.exists() and paths:
        with_icons = [str(m) for m in paths if "data-icon-id" in m.read_text(encoding="utf-8")]
        if with_icons:
            total += subprocess.run([sys.executable, str(icons), "check", *with_icons]).returncode != 0
    print(f"{len(paths)} master(s) checked{'' if width else ' (text not measured: no Open Sans here)'}: {total} problem(s)")
    return 1 if total else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Build PNGs from the governed SVG masters, and check them.")
    ap.add_argument("targets", nargs="*", help="series folders or master files (default: all)")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--layers", action="store_true", help="list each master's layers")
    ap.add_argument("--layer", help="build one layer (panel) only; needs --out")
    ap.add_argument("--drafts", action="store_true", help="build drafts too; needs --out")
    ap.add_argument("--out", type=Path, help="write here instead of the series' art/ folder")
    ap.add_argument("--width", type=int, help="pixels wide (default: 1536 in art/, 3072 elsewhere)")
    a = ap.parse_args(argv)
    paths = masters(a.targets)
    if a.check:
        return check(paths)
    if a.layers:
        for m in paths:
            print(m.name, *("  " + x for x in layers(ET.parse(m).getroot())), sep="\n")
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
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
