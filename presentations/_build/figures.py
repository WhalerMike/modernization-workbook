#!/usr/bin/env python3
"""Put the workbook's illustrated figures into a built deck.

Some decks were laid out around the older drawn diagrams (docs/images/diagrams/*/png). Their build.js still places those
as stand-ins, which fixes the slide's layout; this step swaps each one for the approved illustrated figure that replaced it,
with the figure's own alt text. The headline at the top of the figure is cropped, because the slide has its own title.

figures.json says which figure goes where. One entry per picture:
  slide   the slide's title
  old     the stand-in's file name, without .png
  old-sha1, at   the stand-in as published, and its left and top in inches; a re-rendered or renumbered stand-in is
          matched by its slide, or by its name
  figure  the approved figure
  crop    the part of the figure to show, in its own pixels: left, top, right, bottom
  box     where it goes, in inches: x, y, width, height
  moves   shapes beside it that make room: name, old x, old y, new x, new width, and sometimes new y, new height
  font    how far to scale the text in those shapes (never below 10 pt)

    python presentations/_build/figures.py <deck.pptx> [...]     # change the decks in place (lib.js save() runs it)
    python presentations/_build/figures.py --check <deck.pptx>   # exit 1 if a deck still shows a stand-in

Running it again changes nothing. It works on plain and narrated decks and never touches narration, timings or captions.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import posixpath
import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(__file__).with_name("figures.json")
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
EMU = 914400
MIN_PT = 1000
IMAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"


def stand_ins(root: Path = ROOT) -> dict[str, set[str]]:
    """SHA-1 of every older drawn diagram, with its file names."""
    found: dict[str, set[str]] = {}
    for folder in [*(root / "docs/images/diagrams").glob("*/png"), root / "docs/images/sql-server/diagrams/png"]:
        for p in folder.glob("*.png"):
            found.setdefault(hashlib.sha1(p.read_bytes()).hexdigest(), set()).add(p.stem)
    return found


def alt_text(figure: str) -> str:
    master = ROOT / figure.replace("/art/", "/masters/").replace(".png", ".svg")
    return html.unescape(re.search(r"<desc[^>]*>(.*?)</desc>", master.read_text(encoding="utf-8"), re.S).group(1)).strip()


def frame(el):
    return el.find(P + "xfrm") if el.tag == P + "graphicFrame" else el.find(".//" + A + "xfrm")


def name_of(el) -> str:
    return el.find(".//" + P + "cNvPr").get("name")


def title_of(tree) -> str:
    for sp in tree.iter(P + "sp"):
        ph = sp.find(".//" + P + "ph")
        if ph is not None and ph.get("type") in ("title", "ctrTitle"):
            return "".join(t.text or "" for t in sp.iter(A + "t")).strip()
    return ""


def distance(el, x: float, y: float) -> float:
    off = frame(el)[0]
    return max(abs(int(off.get("x")) / EMU - x), abs(int(off.get("y")) / EMU - y))


def nearest(shapes, x: float, y: float, within: float = 1.0):
    found = min(shapes, key=lambda el: distance(el, x, y), default=None)
    return found if found is not None and distance(found, x, y) < within else None


def move(el, font: float, x: float, w: float, y: float | None = None, h: float | None = None) -> None:
    off, ext = frame(el)[0], frame(el)[1]
    cols = [int(c.get("w")) for c in el.iter(A + "gridCol")]  # a table is as wide as its columns, whatever its frame says
    k = w * EMU / sum(cols) if cols else 1
    off.set("x", str(round(x * EMU)))
    ext.set("cx", str(round(w * EMU)))
    if y is not None:
        off.set("y", str(round(y * EMU)))
        ext.set("cy", str(round(h * EMU)))
    for col in el.iter(A + "gridCol"):
        col.set("w", str(round(int(col.get("w")) * k)))
    if font != 1:
        for props in el.iter(A + "rPr", A + "endParaRPr", A + "defRPr"):
            if props.get("sz") and int(props.get("sz")) > MIN_PT:
                props.set("sz", str(max(MIN_PT, round(int(props.get("sz")) * font / 50) * 50)))


def base_name(deck: Path) -> str:
    return deck.stem.removesuffix("_Narrated")


def apply(deck: Path, entries: list[dict], old: dict[str, set[str]], out: Path | None = None) -> tuple[int, list[dict]]:
    """Swap the stand-ins; returns how many were swapped and the entries not found."""
    src = zipfile.ZipFile(deck)
    names = src.namelist()
    changed: dict[str, bytes] = {}
    media: dict[str, bytes] = {}
    waiting = list(entries)
    done = 0
    old = {**{e["old-sha1"]: {e["old"]} for e in entries}, **old}
    titles = {e["slide"] for e in entries}
    for part in [n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]:
        tree = etree.fromstring(src.read(part))
        title = title_of(tree)
        relpart = f"ppt/slides/_rels/{posixpath.basename(part)}.rels"
        rels = etree.fromstring(src.read(relpart))
        target = {r.get("Id"): posixpath.normpath(posixpath.join("ppt/slides", r.get("Target"))) for r in rels if r.get("TargetMode") != "External"}
        shapes = [el for el in tree.find(".//" + P + "spTree") if el.tag in (P + "sp", P + "pic", P + "graphicFrame", P + "cxnSp") and frame(el) is not None]
        swaps = []
        for pic in [p for p in shapes if p.tag == P + "pic"]:
            names_of = old.get(hashlib.sha1(src.read(target[pic.find(".//" + A + "blip").get(R + "embed")])).hexdigest())
            if names_of is None:
                continue
            free = [e for e in waiting if e not in [x for _, x in swaps]]
            e = min((e for e in free if e["slide"] == title and distance(pic, *e["at"]) < 1), key=lambda e: distance(pic, *e["at"]), default=None)
            if e is None and title not in titles:  # the slide was retitled
                e = next((e for e in free if names_of & {e["old"], Path(e["figure"]).stem}), None)
            if e is not None:
                swaps.append((pic, e))
        if not swaps:
            continue
        for pic, e in swaps:
            data = (ROOT / e["figure"]).read_bytes()
            file = f"ppt/media/figure-{hashlib.sha1(data).hexdigest()[:12]}.png"
            media[file] = data
            rid = next(i for i in (f"rIdFig{n}" for n in range(1, 999)) if all(r.get("Id") != i for r in rels))
            etree.SubElement(rels, "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship",
                             Id=rid, Type=IMAGE, Target="../media/" + posixpath.basename(file))
            blip = pic.find(".//" + A + "blip")
            was = blip.get(R + "embed")
            blip.set(R + "embed", rid)
            for ext in blip.findall(A + "extLst"):
                blip.remove(ext)
            if not any(el.get(k) == was for el in tree.iter() for k in (R + "embed", R + "link", R + "id")):
                rels.remove(next(r for r in rels if r.get("Id") == was))
            fill = pic.find(P + "blipFill")
            for rect in fill.findall(A + "srcRect"):
                fill.remove(rect)
            width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
            left, top, right, bottom = e["crop"]
            crop = etree.Element(A + "srcRect", l=str(round(left / width * 100000)), t=str(round(top / height * 100000)),
                                 r=str(round((width - right) / width * 100000)), b=str(round((height - bottom) / height * 100000)))
            fill.insert(list(fill).index(blip) + 1, crop)
            x, y, w, h = e["box"]
            off, size = frame(pic)[0], frame(pic)[1]
            off.set("x", str(round(x * EMU))), off.set("y", str(round(y * EMU)))
            size.set("cx", str(round(w * EMU))), size.set("cy", str(round(h * EMU)))
            pic.find(".//" + P + "cNvPr").set("descr", alt_text(e["figure"]))
            todo = [(nearest([el for el in shapes if name_of(el) == n], ox, oy), new) for n, ox, oy, *new in e.get("moves", [])]
            for el, new in todo:
                if el is not None:
                    move(el, e.get("font", 1), *new)
            waiting.remove(e)
            done += 1
        changed[part] = etree.tostring(tree, xml_declaration=True, encoding="UTF-8", standalone=True)
        changed[relpart] = etree.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
    if done:
        used = set()
        for n in names:
            if n.endswith(".rels"):
                folder = posixpath.dirname(posixpath.dirname(n))
                for r in etree.fromstring(changed.get(n) or src.read(n)):
                    if r.get("TargetMode") != "External":
                        used.add(posixpath.normpath(posixpath.join(folder, r.get("Target"))).lstrip("/"))
        tmp = (out or deck).with_suffix(".tmp")
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for item in src.infolist():
                if item.filename.startswith("ppt/media/") and item.filename not in used:
                    continue
                z.writestr(item, changed.get(item.filename) or src.read(item), compress_type=item.compress_type)
            for file, data in media.items():
                if file not in names:
                    z.writestr(file, data, compress_type=zipfile.ZIP_STORED)
        src.close()
        os.replace(tmp, out or deck)
    return done, waiting


def leftovers(deck: Path, old: dict[str, set[str]]) -> list[str]:
    with zipfile.ZipFile(deck) as z:
        return [n for n in z.namelist() if n.startswith("ppt/media/") and hashlib.sha1(z.read(n)).hexdigest() in old]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("decks", nargs="+", type=Path)
    ap.add_argument("--check", action="store_true", help="only report decks that still show a stand-in")
    args = ap.parse_args()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    old, bad = stand_ins(), 0
    for deck in args.decks:
        if not args.check and base_name(deck) in data:
            done, missing = apply(deck, data[base_name(deck)], old)
            print(f"{deck.name}: {done} figure(s) placed")
        left = leftovers(deck, old)
        if left:
            bad += 1
            print(f"{deck.name}: still shows {len(left)} older diagram(s): {', '.join(left)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
