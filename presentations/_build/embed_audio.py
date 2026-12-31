"""Build the narrated, self-running version of a deck without PowerPoint (any computer, or a GitHub runner).

Usage:  python presentations/_build/embed_audio.py presentations/<folder>/<Base>.pptx

Run narrate.py and captions.py first. It writes <Base>_Narrated.pptx with the same result as build_narrated.ps1
without -Video: each slide's clip just off the right edge, set to play by itself; each slide advancing after its
transition, its clip and a 2-second pause; the slides after the narrated ones (Backup) dropped; and the caption
tracks embedded by a11y_fix.py. An MP4 still needs PowerPoint (build_narrated.ps1 -Video or export_mp4.ps1).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.media import SPEAKER_IMAGE_BYTES
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.util import Pt

HERE = Path(__file__).resolve().parent
PAUSE = 2.0                # the same rule as build_narrated.ps1 and captions.py
DEFAULT_TRANSITION = 2.0
MEDIA = "http://schemas.microsoft.com/office/2007/relationships/media"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
P14 = "http://schemas.microsoft.com/office/powerpoint/2010/main"
XMLNS = (f'xmlns:p="{P}" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p14="{P14}" '
         'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
         'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"')
NO_TRANSITION = (f'<mc:AlternateContent {XMLNS}><mc:Choice Requires="p14"><p:transition spd="slow" p14:dur="2000"/></mc:Choice>'
                 '<mc:Fallback><p:transition spd="slow"/></mc:Fallback></mc:AlternateContent>')


def picture(shape_id: int, audio: str, media: str, icon: str, x: int) -> str:
    return (f'<p:pic {XMLNS}><p:nvPicPr><p:cNvPr id="{shape_id}" name="Narration" descr="Narration for this slide; captions available"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr><a:audioFile r:link="{audio}"/><p:extLst>'
            f'<p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}"><p14:media r:embed="{media}"/></p:ext></p:extLst></p:nvPr></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{icon}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{Pt(10)}"/><a:ext cx="{Pt(24)}" cy="{Pt(24)}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')


def timing(shape_id: int, ms: int) -> str:
    """Play the clip when the slide starts: the effect PowerPoint writes for build_narrated.ps1."""
    def cond(evt):
        return f'<p:cond evt="{evt}" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
    return (f'<p:timing {XMLNS}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
            '<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            '<p:par><p:cTn id="5" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="withEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>'
            f'<p:cmd type="call" cmd="playFrom(0.0)"><p:cBhvr><p:cTn id="6" dur="{ms}" fill="hold"/><p:tgtEl><p:spTgt spid="{shape_id}"/></p:tgtEl></p:cBhvr></p:cmd>'
            '</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn>'
            f'<p:prevCondLst>{cond("onPrev")}</p:prevCondLst><p:nextCondLst>{cond("onNext")}</p:nextCondLst></p:seq>'
            '</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')


def main(deck: Path) -> None:
    folder = deck.parent / f"narration_{deck.stem}"
    durations = {int(k): v for k, v in json.loads((folder / "durations.json").read_text(encoding="utf-8")).items()}
    if not (folder / "slide01.vtt").exists():
        sys.exit(f"no captions in {folder}: run captions.py first")
    # Stop before building on a clip recorded from older text, or one that isn't the take durations.json describes.
    subprocess.run([sys.executable, str(HERE.parents[1] / "scripts" / "check_narration_audio.py"), "--clips-only", str(deck.parent)], check=True)
    prs = Presentation(deck)
    ids = prs.slides._sldIdLst
    dropped = set()
    for sld in list(ids)[len(durations):]:
        dropped.add(sld.get("id"))
        prs.part.drop_rel(sld.rId)
        ids.remove(sld)
    # A section that still lists a dropped slide makes PowerPoint offer to repair the deck.
    for section in list(prs.part._element.iter(f"{{{P14}}}section")):
        entries = list(section.iter(f"{{{P14}}}sldId"))
        for e in entries:
            if e.get("id") in dropped:
                e.getparent().remove(e)
        if entries and not list(section.iter(f"{{{P14}}}sldId")):
            section.getparent().remove(section)
    icon = Part(PackURI("/ppt/media/narration_icon.png"), "image/png", prs.part.package, SPEAKER_IMAGE_BYTES)
    for i, slide in enumerate(prs.slides, 1):
        root = slide._element
        if root.find(f"{{{P}}}timing") is not None:
            sys.exit(f"slide {i} already has animations; build that deck with build_narrated.ps1")
        clip = Part(PackURI(f"/ppt/media/narration{i:02d}.mp3"), "audio/mpeg", prs.part.package, (folder / f"slide{i:02d}.mp3").read_bytes())
        shape_id = max(int(e.get("id")) for e in root.iter(f"{{{P}}}cNvPr")) + 1
        rel = slide.part.relate_to
        root.cSld.spTree.append(etree.fromstring(picture(shape_id, rel(clip, RT.AUDIO), rel(clip, MEDIA), rel(icon, RT.IMAGE), prs.slide_width + Pt(20))))
        if not list(root.iter(f"{{{P}}}transition")):
            root.find(f"{{{P}}}clrMapOvr").addnext(etree.fromstring(NO_TRANSITION))
        dur = next((float(t.get(f"{{{P14}}}dur")) / 1000 for t in root.iter(f"{{{P}}}transition") if t.get(f"{{{P14}}}dur")), DEFAULT_TRANSITION)
        for t in root.iter(f"{{{P}}}transition"):
            t.set("advTm", str(round((dur + durations[i] + PAUSE) * 1000)))
        after = root.find(f"{{{P}}}clrMapOvr").getnext()   # the transition, wrapped or not
        after.addnext(etree.fromstring(timing(shape_id, round(durations[i] * 1000))))
    out = deck.with_name(f"{deck.stem}_Narrated.pptx")
    prs.save(out)
    subprocess.run([sys.executable, str(HERE / "a11y_fix.py"), str(out), "--captions", str(folder)], check=True)
    print(f"wrote {out}: {len(durations)} narrated slides, {len(dropped)} backup slide(s) left out")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
