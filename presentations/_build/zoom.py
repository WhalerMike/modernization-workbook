"""Write a picture tour's crops and transitions into a built deck, in place (run by illustrated.js).

Usage:  python presentations/_build/zoom.py <deck.pptx> <spec.json>

The spec maps a slide number to {"name": the picture's name, "crop": [left, top, right, bottom] as fractions
cut from each side, "morph": true when the slide continues the figure of the slide before}. pptxgenjs can't
write either, and it stores a picture again for every slide that shows it, so identical pictures are also merged
into one file. The crop becomes the picture's a:srcRect, and the slide gets a Morph transition (or a short
fade when a new figure starts, and in versions of PowerPoint without Morph).
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

from lxml import etree

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS = {"a": A, "p": P}
FADE = ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="%s">'
        '<mc:Choice xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" Requires="p14">'
        '<p:transition spd="med" p14:dur="700"><p:fade/></p:transition></mc:Choice>'
        '<mc:Fallback><p:transition spd="med"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>' % P)
MORPH = ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" xmlns:p="%s">'
         '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
         '<p:transition spd="slow" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" p14:dur="1500">'
         '<p159:morph option="byObject"/></p:transition></mc:Choice>'
         '<mc:Fallback><p:transition spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>' % P)


def main(deck: Path, spec: dict) -> None:
    with zipfile.ZipFile(deck) as z:
        parts = [(i, z.read(i.filename)) for i in z.infolist()]
    first, same = {}, {}
    for info, data in parts:
        if info.filename.startswith("ppt/media/"):
            keep = first.setdefault(hashlib.sha256(data).digest(), info.filename)
            if keep != info.filename:
                same[info.filename] = keep
    out = []
    for info, data in parts:
        n = info.filename
        if n in same:
            continue
        if n.endswith(".rels"):
            root = etree.fromstring(data)
            for rel in root:
                target = "ppt/media/" + rel.get("Target", "").rsplit("/", 1)[-1]
                if "/media/" in rel.get("Target", "") and target in same:
                    rel.set("Target", "../media/" + same[target].rsplit("/", 1)[-1])
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        if n.startswith("ppt/slides/slide") and n.endswith(".xml"):
            no = n[len("ppt/slides/slide"):-4]
            root = etree.fromstring(data)
            s = spec.get(no)
            if s:
                pics = [p for p in root.iter(f"{{{P}}}pic") if p.find("p:nvPicPr/p:cNvPr", NS).get("name") == s["name"]]
                if len(pics) != 1:
                    sys.exit(f"slide {no}: {len(pics)} pictures named {s['name']}")
                fill = pics[0].find("p:blipFill", NS)
                for old in fill.findall("a:srcRect", NS):
                    fill.remove(old)
                rect = etree.Element(f"{{{A}}}srcRect", {k: str(round(v * 100000)) for k, v in zip("ltrb", s["crop"]) if round(v * 100000)})
                fill.insert(list(fill).index(fill.find("a:blip", NS)) + 1, rect)
            root.find("p:clrMapOvr", NS).addnext(etree.fromstring(MORPH if s and s["morph"] else FADE))
            data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
        out.append((info, data))
    with zipfile.ZipFile(deck, "w", zipfile.ZIP_DEFLATED) as z:
        for info, data in out:
            z.writestr(info.filename, data)
    print(f"{len(spec)} close-ups and figures cropped, {sum(s['morph'] for s in spec.values())} Morph transitions")


if __name__ == "__main__":
    main(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
