#!/usr/bin/env python3
"""Find, insert and check the workbook's icons. Read README.md in this folder first.

    python assets/icons/icon.py find key vault            search aliases and every catalog
    python assets/icons/icon.py get entra_id --x 40 --y 20 --size 32
                                                          an SVG group to paste into a figure
    python assets/icons/icon.py get key_vault --file key-vault.svg
                                                          the original icon as its own file
    python assets/icons/icon.py check figure.svg          every library icon in a figure is unaltered
    python assets/icons/icon.py check                     the library itself, and every figure in docs/ and presentations/
    python assets/icons/icon.py pack icons.zip            the alias icons as files, to upload to an AI tool that can't reach the repository
    python assets/icons/icon.py build                     rebuild the icon files, catalogs and catalog pages from source-packages/

`get` takes an icon ID or an alias. Python 3.9 or later, standard library only (`pack` adds
PNG copies when rsvg-convert is installed).
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFESTS = HERE / "manifests"
PACKAGES = HERE / "source-packages" / "microsoft"
ALIASES = MANIFESTS / "semantic-aliases.csv"
DIAGRAM_NAMES = MANIFESTS / "diagram-names.csv"
PROVENANCE = MANIFESTS / "package-provenance.csv"
FIELDS = ["icon_id", "official_name", "kind", "path", "native_size", "sha256", "source_package", "source_path", "status"]
SIZE = 48
SVG_NS = "http://www.w3.org/2000/svg"

# Collections unpacked into files. `kind` says whose icon it is: a vendor's ("product") or the workbook's own ("fmw").
COLLECTIONS = {
    "azure": {"package": "Azure_Public_Service_Icons_V25.zip", "folder": "microsoft/azure", "kind": "product", "title": "Microsoft Azure"},
    "entra": {"package": "Microsoft Entra architecture icons - Oct 2023.zip", "folder": "microsoft/entra", "kind": "product", "title": "Microsoft Entra"},
    "power-platform": {"package": "Power-Platform-icons-scalable.zip", "folder": "microsoft/power-platform", "kind": "product",
                       "title": "Microsoft Power Platform"},
    "dynamics-365": {"package": "Dynamics-365-icons-scalable.zip", "folder": "microsoft/dynamics-365", "kind": "product",
                     "title": "Microsoft Dynamics 365"},
    "fabric": {"package": "Icons.zip", "folder": "microsoft/fabric", "kind": "product", "title": "Microsoft Fabric"},
    "aws": {"package": "Icon-package_07312026.zip", "folder": "aws", "kind": "product", "title": "Amazon Web Services"},
    "google-cloud": {"package": "", "folder": "google-cloud", "kind": "product", "title": "Google Cloud"},
    "fmw": {"package": "", "folder": "fmw", "kind": "fmw", "title": "Workbook originals"},
}


def fail(message: str) -> None:
    sys.exit(f"icon.py: {message}")


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def sha256(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def catalog_file(collection: str) -> Path:
    return MANIFESTS / f"icon-catalog-{collection}.csv"


def catalog() -> dict[str, dict]:
    """Every unpacked icon, by ID."""
    return {r["icon_id"]: r for c in COLLECTIONS for r in read_csv(catalog_file(c))}


class Library:
    """The catalogs and aliases, read once."""

    def __init__(self) -> None:
        self.icons = catalog()
        self.aliases = {r["concept"]: r for r in read_csv(ALIASES)}

    def resolve(self, name: str) -> str:
        """An icon ID from an ID or an alias."""
        key = re.sub(r"[\s-]+", "_", name.strip().lower())
        if key in self.aliases:
            row = self.aliases[key]
            if not row["icon_id"]:
                fail(f"{key}: no icon may be used for this. {row['meaning']}")
            return row["icon_id"]
        return name

    def load(self, icon_id: str) -> tuple[bytes, str]:
        """An icon's original bytes and its kind (product or fmw)."""
        if icon_id in self.icons:
            row = self.icons[icon_id]
            body = (HERE / row["path"]).read_bytes()
            if sha256(body) != row["sha256"]:
                fail(f"{icon_id}: {row['path']} differs from the catalog's SHA-256")
            return body, row["kind"]
        fail(f"{icon_id}: no such icon or alias; try: icon.py find <words>")
        raise AssertionError


# ------------------------------------------------------------------ inserting


def namespaced(text: str, prefix: str) -> str:
    """Give the icon's own IDs and CSS classes a prefix, so two icons in one figure can't clash."""
    ids = set(re.findall(r'(?<![\w-])id="([^"]+)"', text))
    text = re.sub(r'(?<![\w-])id="([^"]+)"', lambda m: f'id="{prefix}-{m[1]}"', text)
    text = re.sub(r"url\((['\"]?)#([^)'\"]+)\1\)", lambda m: f"url(#{prefix}-{m[2]})" if m[2] in ids else m[0], text)
    text = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}-{m[1]}"' if m[1] in ids else m[0], text)
    classes = {c for v in re.findall(r'(?<![\w-])class="([^"]+)"', text) for c in v.split()}
    if classes:
        text = re.sub(r'(?<![\w-])class="([^"]+)"', lambda m: 'class="' + " ".join(f"{prefix}-{c}" for c in m[1].split()) + '"', text)
        text = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m[1] + re.sub(
            r"\.([A-Za-z_][\w-]*)", lambda c: f".{prefix}-{c[1]}" if c[1] in classes else c[0], m[2]) + m[3], text, flags=re.S)
    return text


def group(lib: Library, icon_id: str, element_id: str, x: float = 0, y: float = 0, size: float = SIZE) -> str:
    """The icon as one <g>, scaled evenly to fit `size`, tagged so `check` can verify it."""
    body, _ = lib.load(icon_id)
    text = body.decode("utf-8-sig").replace("\r\n", "\n")
    root = re.search(r"<svg\b([^>]*)>(.*)</svg>", text, re.S)
    attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', root[1]))
    if attrs.get("viewBox"):
        left, top, width, height = (float(v) for v in re.split(r"[\s,]+", attrs["viewBox"].strip()))
    else:
        left = top = 0.0
        width, height = (float(re.sub(r"[^\d.]", "", attrs[k])) for k in ("width", "height"))
    scale = size / max(width, height)
    dx = x + (size - width * scale) / 2 - left * scale
    dy = y + (size - height * scale) / 2 - top * scale
    inner = re.sub(r"<!--.*?-->|<title\b[^>]*>.*?</title>|<title\b[^>]*/>|<desc\b[^>]*>.*?</desc>", "", root[2], flags=re.S)
    inner = namespaced(inner, element_id).strip()
    out = [f'id="{element_id}"', f'data-icon-id="{icon_id}"', f'data-icon-sha256="{sha256(body)}"']
    if "xlink:" in inner:
        out.append('xmlns:xlink="http://www.w3.org/1999/xlink"')
    if attrs.get("fill"):
        out.append(f'fill="{attrs["fill"]}"')
    out.append(f'transform="translate({dx:.6g} {dy:.6g}) scale({scale:.6g})"')
    return f"<g {' '.join(out)}>\n{inner}\n</g>"


def element_id_for(icon_id: str) -> str:
    return "icon-" + slug(icon_id)


# ------------------------------------------------------------------ checking


def canonical(element: ET.Element) -> str:
    return "".join(ET.canonicalize(ET.tostring(child, encoding="unicode"), strip_text=True) for child in element)


def check_figure(lib: Library, path: Path) -> list[str]:
    """Problems with the library icons in one SVG. An icon with no data-icon-id can't be recognized."""
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        return [f"not well-formed SVG: {e}"]
    problems, seen = [], set()
    for g in tree.iter():
        icon_id = g.get("data-icon-id")
        if icon_id is None:
            continue
        eid = g.get("id", "")
        label = f"{icon_id} ({eid or 'no id'})"
        if not re.fullmatch(r"[A-Za-z][\w-]*", eid):
            problems.append(f"{label}: the group needs an id")
            continue
        if eid in seen:
            problems.append(f"{label}: the id is used twice; give each copy its own with --id")
        seen.add(eid)
        try:
            want = ET.fromstring(f'<svg xmlns="{SVG_NS}">{group(lib, icon_id, eid)}</svg>')[0]
        except SystemExit as e:
            problems.append(f"{label}: {e}")
            continue
        if canonical(want) != canonical(g) or any(want.get(a) != g.get(a) for a in ("fill", "data-icon-sha256")) or any(
                g.get(a) for a in ("style", "filter", "opacity", "stroke", "clip-path", "mask")):
            problems.append(f"{label}: the artwork was changed; insert it again with icon.py get")
        t = re.fullmatch(r"\s*translate\([^()]*\)\s*(?:scale\(\s*([\d.eE+-]+)(?:[\s,]+([\d.eE+-]+))?\s*\))?\s*", g.get("transform", "translate(0)"))
        if not t or (t[1] and (float(t[1]) <= 0 or (t[2] and t[1] != t[2]))):
            problems.append(f"{label}: only move it and scale it evenly; never rotate, flip or stretch it")
    return problems


def check_library(lib: Library) -> list[str]:
    problems = []
    listed = set()
    for icon_id, row in lib.icons.items():
        path = HERE / row["path"]
        listed.add(row["path"])
        if not path.is_file():
            problems.append(f"{icon_id}: {row['path']} is missing")
        elif sha256(path.read_bytes()) != row["sha256"]:
            problems.append(f"{icon_id}: {row['path']} differs from its SHA-256; run icon.py build")
    total = sum(len(read_csv(catalog_file(c))) for c in COLLECTIONS)
    if total != len(lib.icons):
        problems.append("an icon ID is used twice")
    for folder in ("microsoft", "aws", "google-cloud", "fmw"):
        for p in (HERE / folder).rglob("*.svg"):
            if p.relative_to(HERE).as_posix() not in listed:
                problems.append(f"{p.relative_to(HERE).as_posix()}: not in a catalog")
    for r in read_csv(PROVENANCE):
        p = PACKAGES / r["package"]
        if r["in_repository"] == "yes" and (not p.is_file() or sha256(p.read_bytes()) != r["sha256"]):
            problems.append(f"source package {r['package']}: missing, or differs from its SHA-256")
    rows = read_csv(ALIASES)
    if len(rows) != len(lib.aliases):
        problems.append("semantic-aliases.csv: a concept is listed twice")
    names = read_csv(DIAGRAM_NAMES)
    if len(names) != len({r["name"] for r in names}):
        problems.append("diagram-names.csv: a name is listed twice")
    for what, r in [(r["concept"], r) for r in rows if r["icon_id"]] + [(r["name"], r) for r in names]:
        try:
            lib.load(r["icon_id"])
        except SystemExit as e:
            problems.append(f"{what}: {e}")
    return problems


def cmd_check(lib: Library, files: list[str]) -> int:
    problems, count = [], 0
    if files:
        paths = [Path(f) for f in files]
    else:
        problems += check_library(lib)
        paths = [p for d in ("docs", "presentations") for p in sorted((ROOT / d).rglob("*.svg")) if b"data-icon-id" in p.read_bytes()]
    for p in paths:
        if not p.is_file():
            problems.append(f"{p}: no such file")
            continue
        n = p.read_bytes().count(b"data-icon-id=")
        count += n
        problems += [f"{p}: {x}" for x in check_figure(lib, p)]
        if files and not n:
            problems.append(f"{p}: no library icon found. Icons inserted with icon.py get carry data-icon-id; any other icon can't be verified")
    for x in problems:
        print(x)
    print(f"{len(paths)} figure(s), {count} library icon(s) checked; {len(problems)} problem(s)")
    return 1 if problems else 0


# ------------------------------------------------------------------ finding


def cmd_find(lib: Library, words: list[str], limit: int) -> int:
    words = [w.lower().replace("-", " ").replace("_", " ") for w in words]
    hit = lambda *text: all(w in " ".join(text).lower().replace("-", " ").replace("_", " ") for w in words)
    out = []
    for r in lib.aliases.values():
        if hit(r["concept"], r["meaning"], r["icon_id"]):
            out.append(f"alias    {r['concept']} -> {r['icon_id'] or 'NO ICON'}  ({r['meaning']})")
    for i, r in lib.icons.items():
        if hit(i, r["official_name"]):
            out.append(f"{r['kind']:<8} {i}  ({r['official_name']})")
    print("\n".join(out[:limit]))
    print(f"{len(out)} match(es)" + (f"; showing {limit}, add a word or --limit" if len(out) > limit else ""), file=sys.stderr)
    return 0 if out else 1


# ------------------------------------------------------------------ building


def package_icons(collection: str, z: zipfile.ZipFile) -> list[tuple[str, str, str, str]]:
    """(source path, official name, ID to use if new, file name) of each SVG to unpack."""
    out = []
    names = sorted(n for n in z.namelist() if n.lower().endswith(".svg"))
    if collection == "fabric":  # product and item icons only, one file per name and style: the largest size
        best: dict[tuple[str, str], tuple[int, str]] = {}
        for n in names:
            m = re.fullmatch(r".*/(.+)_(\d+)_(color|item|non-item)\.svg", n)
            if m:
                best[m[1], m[3]] = max(best.get((m[1], m[3]), (0, "")), (int(m[2]), n))
        for (name, style), (size, n) in sorted(best.items()):
            out.append((n, f"{name.replace('_', ' ')} ({style})", f"microsoft:fabric:{slug(name)}:{size}:{style}", f"{slug(name)}-{size}-{style}"))
        return out
    for n in names:
        tail = n.rsplit("/", 1)[-1][:-4]
        if collection == "azure":
            name = re.sub(r"^\d+ ?-icon-service-", "", tail).strip().replace("-", " ")
            s = slug(name)
            out.append((n, name, f"microsoft:azure:{s}", s))
        else:
            name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", tail.replace("_scalable", ""))
            out.append((n, name, f"microsoft:{collection}:{slug(name)}", slug(name)))
    return out


def size_of(body: bytes) -> str:
    root = re.search(rb"<svg\b[^>]*>", body)[0].decode()
    v = re.search(r'viewBox="([^"]+)"', root)
    w, h = re.split(r"[\s,]+", v[1].strip())[2:] if v else (re.search(rf'\b{k}="([\d.]+)', root)[1] for k in ("width", "height"))
    return f"{float(w):g}x{float(h):g}"


def build_collection(collection: str) -> tuple[list[dict], list[dict]]:
    """Unpack one package. An icon already in the catalog keeps its ID, by source path or by content."""
    info = COLLECTIONS[collection]
    old = read_csv(catalog_file(collection))
    package = PACKAGES / info["package"]
    if not info["package"] or not package.is_file():
        for r in old:  # its package isn't kept here: the committed files are the source
            r["sha256"] = sha256((HERE / r["path"]).read_bytes()) if collection == "fmw" else r["sha256"]
        return old, []
    by_path = {r["source_path"]: r for r in old}
    by_hash = {r["sha256"]: r for r in old}
    ids = {r["icon_id"]: r["sha256"] for r in old}
    rows: dict[str, dict] = {}
    copies = []
    with zipfile.ZipFile(package) as z:
        items = [(z.read(i[0]), *i) for i in package_icons(collection, z)]
    items.sort(key=lambda i: (i[1] not in by_path, i[1]))  # known icons first, so a duplicate is recorded against them
    for body, source, name, icon_id, stem in items:
        digest = sha256(body)
        if digest in rows:
            copies.append({"sha256": digest, "icon_id": rows[digest]["icon_id"], "source_package": info["package"], "duplicate_source_path": source})
            continue
        known = by_path.get(source) or by_hash.get(digest)
        if known:
            icon_id, path = known["icon_id"], known["path"]
        else:
            n, base, base_stem = 2, icon_id, stem
            while icon_id in ids:  # two different drawings with one name
                icon_id, stem, n = f"{base}-{n}", f"{base_stem}-{n}", n + 1
            path = f"{info['folder']}/{stem}.svg"
        ids[icon_id] = digest
        (HERE / path).parent.mkdir(parents=True, exist_ok=True)
        (HERE / path).write_bytes(body)
        rows[digest] = {"icon_id": icon_id, "official_name": name, "kind": info["kind"], "path": path, "native_size": size_of(body),
                        "sha256": digest, "source_package": info["package"], "source_path": source, "status": "current"}
    kept = {r["icon_id"] for r in rows.values()}
    retired = [{**r, "status": "retired"} for r in old if r["icon_id"] not in kept]  # gone from a newer package: figures may still use it
    return sorted([*rows.values(), *retired], key=lambda r: r["icon_id"]), copies


def standalone(lib: Library, icon_id: str) -> str:
    g = group(lib, icon_id, element_id_for(icon_id))
    return f'<svg xmlns="{SVG_NS}" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">{g}</svg>'


def alias_groups(lib: Library) -> dict[str, list[dict]]:
    out = defaultdict(list)
    for r in lib.aliases.values():
        out[r["group"]].append(r)
    return out


def alias_sheet(lib: Library) -> str:
    """A picture of every alias and its icon, for reviewing the choices."""
    cols, cw, ch, y, out, n = 6, 190, 84, 24, [], 0
    for title, rows in alias_groups(lib).items():
        rows = [r for r in rows if r["icon_id"]]
        if not rows:
            continue
        out.append(f'<text x="24" y="{y + 16}" font-size="16" font-weight="700">{html.escape(title)}</text>')
        y += 32
        for i, r in enumerate(rows):
            x, yy, n = 24 + (i % cols) * cw, y + (i // cols) * ch, n + 1
            out.append(group(lib, r["icon_id"], f"alias-{n}", x, yy, 36))
            out.append(f'<text x="{x}" y="{yy + 54}" font-size="12">{html.escape(r["concept"])}</text>')
        y += -(-len(rows) // cols) * ch + 12
    return (f'<svg xmlns="{SVG_NS}" width="{24 + cols * cw}" height="{y}" viewBox="0 0 {24 + cols * cw} {y}" '
            f'font-family="Inter, Segoe UI, Arial, sans-serif"><rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n")


def catalog_html(lib: Library) -> str:
    """A searchable page of every unpacked icon and every alias. Opens from a checkout; it needs no server."""
    cards = []
    for r in lib.aliases.values():
        if r["icon_id"]:
            data = base64.b64encode(standalone(lib, r["icon_id"]).encode()).decode()
            cards.append((f"data:image/svg+xml;base64,{data}", r["concept"], r["icon_id"], r["meaning"], "Aliases"))
    for c, info in COLLECTIONS.items():
        cards += [(f"../{r['path']}", r["official_name"], r["icon_id"], r["native_size"], info["title"]) for r in lib.icons.values()
                  if r["path"].startswith(info["folder"] + "/")]
    body = "\n".join(f'<figure data-c="{html.escape(c)}"><img loading="lazy" src="{html.escape(src)}" alt=""><figcaption><b>{html.escape(name)}</b>'
                     f"<code>{html.escape(i)}</code><span>{html.escape(note)}</span></figcaption></figure>" for src, name, i, note, c in cards)
    options = "".join(f"<option>{html.escape(t)}</option>" for t in ["Aliases", *(i["title"] for i in COLLECTIONS.values())])
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Icon catalog</title>
<style>
body{{font:14px/1.4 Inter,"Segoe UI",Arial,sans-serif;margin:0;color:#0f172a;background:#fff}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #cbd5e1;padding:12px 20px;display:flex;gap:12px;flex-wrap:wrap;align-items:center}}
h1{{font-size:18px;margin:0 12px 0 0}} input,select{{font:inherit;padding:6px 8px;border:1px solid #64748b;border-radius:6px}} input{{width:260px}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;padding:20px}}
figure{{margin:0;border:1px solid #e2e8f0;border-radius:8px;padding:12px}} figure[hidden]{{display:none}} img{{width:48px;height:48px;object-fit:contain}}
figcaption>*{{display:block;overflow-wrap:anywhere}} code{{font-size:12px;user-select:all;color:#1d4ed8}} span{{font-size:12px;color:#475569}}
</style></head><body>
<header><h1>Icon catalog</h1><input id="q" type="search" placeholder="Search name or ID" aria-label="Search name or ID">
<select id="c" aria-label="Collection"><option value="">All collections</option>{options}</select><span id="n"></span></header>
<main>
{body}
</main>
<script>
const q=document.getElementById("q"),c=document.getElementById("c"),n=document.getElementById("n"),all=[...document.querySelectorAll("figure")];
const text=all.map(f=>f.innerText.toLowerCase().replace(/[-_:]/g," "));
function show(){{const w=q.value.toLowerCase().replace(/[-_:]/g," ").split(/\\s+/);let k=0;
all.forEach((f,i)=>{{const ok=(!c.value||f.dataset.c===c.value)&&w.every(x=>text[i].includes(x));f.hidden=!ok;k+=ok}});n.textContent=k+" icons"}}
q.oninput=c.onchange=show;show();
</script></body></html>
"""


def catalog_index(lib: Library) -> str:
    out = ["# Icon catalog", "",
           "Generated by `python assets/icons/icon.py build`. How to use the icons: [README](../README.md). "
           "To search every icon by picture, open [icon-catalog.html](icon-catalog.html) from a checkout of the repository.", "",
           "## Collections", "", "| Collection | Icons | Catalog |", "|---|---|---|"]
    for c, info in COLLECTIONS.items():
        out.append(f"| {info['title']} | {len(read_csv(catalog_file(c))):,} | [icon-catalog-{c}.csv](../manifests/icon-catalog-{c}.csv) |")
    out += ["", "## Aliases", "", "The icon chosen for each concept in [semantic-aliases.csv](../manifests/semantic-aliases.csv).", "",
            "![Every alias in semantic-aliases.csv with its icon, grouped by subject](aliases.svg)"]
    for title, rows in alias_groups(lib).items():
        out += ["", f"### {title}", "", "| Concept | Icon ID | Meaning |", "|---|---|---|"]
        out += [f"| {r['concept']} | {'`' + r['icon_id'] + '`' if r['icon_id'] else 'No icon'} | {r['meaning']} |" for r in rows]
    return "\n".join(out) + "\n"


def cmd_build() -> int:
    duplicates = []
    for c in COLLECTIONS:
        rows, copies = build_collection(c)
        write_csv(catalog_file(c), FIELDS, rows)
        duplicates += copies
        print(f"{c}: {len(rows)} icon(s), {len(copies)} duplicate(s) not unpacked")
    write_csv(MANIFESTS / "duplicate-assets.csv", ["sha256", "icon_id", "source_package", "duplicate_source_path"], duplicates)
    provenance = read_csv(PROVENANCE)
    for r in provenance:
        p = PACKAGES / r["package"]
        if p.is_file():
            r.update(in_repository="yes", sha256=sha256(p.read_bytes()), bytes=str(p.stat().st_size))
    write_csv(PROVENANCE, list(provenance[0]), provenance)
    lib = Library()
    out = HERE / "catalog"
    for name, text in (("aliases.svg", alias_sheet(lib)), ("icon-catalog.html", catalog_html(lib)), ("index.md", catalog_index(lib))):
        (out / name).write_text(text, encoding="utf-8", newline="\n")
    return 0


# ------------------------------------------------------------------ packing


def cmd_pack(lib: Library, target: str) -> int:
    """The alias icons as separate files, with the instructions, for an AI tool that takes uploads."""
    rsvg = shutil.which("rsvg-convert")
    rows = [r for r in lib.aliases.values() if r["icon_id"]]
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z, tempfile.TemporaryDirectory() as tmp:
        z.writestr("READ-ME-FIRST.txt", PACK_README)
        z.write(ALIASES, "semantic-aliases.csv")
        z.write(PROVENANCE, "package-provenance.csv")
        for r in rows:
            svg = standalone(lib, r["icon_id"])
            z.writestr(f"svg/{r['concept']}.svg", svg)
            if rsvg:
                a, b = Path(tmp) / "a.svg", Path(tmp) / "a.png"
                a.write_text(svg, encoding="utf-8")
                subprocess.run([rsvg, "-w", "256", "-h", "256", "-o", str(b), str(a)], check=True)
                z.write(b, f"png/{r['concept']}.png")
    print(f"{target}: {len(rows)} icon(s), SVG" + (" and PNG" if rsvg else " only (install rsvg-convert for PNG copies)"))
    return 0


PACK_README = """Icons for the Federal Modernization Workbook's figures and documents

1. Look up the concept in semantic-aliases.csv. The file is svg/<concept>.svg (or png/<concept>.png for Word and PowerPoint).
2. Insert the file as it is. Never retype, trace or redraw an icon.
3. Never crop, rotate, flip, stretch or recolor an icon. Put the product's name next to a product icon.
4. A concept with an empty icon_id has no icon that may be used: draw a plain labeled box instead.
5. A concept that isn't listed: say so and draw a plain labeled box. Never invent an icon or an icon ID.
6. The icons belong to their vendors, whose terms are in package-provenance.csv.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Find, insert and check the workbook's icons.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("find", help="search aliases and catalogs")
    p.add_argument("words", nargs="+")
    p.add_argument("--limit", type=int, default=40)
    p = sub.add_parser("get", help="print an icon as an SVG group, or save the original file")
    p.add_argument("icon", help="an icon ID or an alias")
    p.add_argument("--x", type=float, default=0)
    p.add_argument("--y", type=float, default=0)
    p.add_argument("--size", type=float, default=SIZE)
    p.add_argument("--id", default="", help="the group's id; needed when one figure uses an icon twice")
    p.add_argument("--file", default="", help="save the original, unmodified SVG here instead")
    p = sub.add_parser("check", help="check figures, or the whole library")
    p.add_argument("files", nargs="*")
    p = sub.add_parser("pack", help="zip the alias icons for upload to an AI tool")
    p.add_argument("target")
    sub.add_parser("build", help="rebuild files, catalogs and pages from source-packages/")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if a.cmd == "build":
        return cmd_build()
    lib = Library()
    if a.cmd == "find":
        return cmd_find(lib, a.words, a.limit)
    if a.cmd == "check":
        return cmd_check(lib, a.files)
    if a.cmd == "pack":
        return cmd_pack(lib, a.target)
    icon_id = lib.resolve(a.icon)
    if a.file:
        Path(a.file).write_bytes(lib.load(icon_id)[0])
        print(f"{a.file}: {icon_id}")
        return 0
    if a.size <= 0:
        fail("--size must be more than 0")
    print(group(lib, icon_id, a.id or element_id_for(icon_id), a.x, a.y, a.size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
