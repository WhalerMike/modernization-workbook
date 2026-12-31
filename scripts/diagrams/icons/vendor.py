"""Copy the product icons the diagrams use out of Microsoft's, AWS's and Google Cloud's official icon downloads.

    python scripts/diagrams/icons/vendor.py                          every set whose download is in InBox/Icons/
    python scripts/diagrams/icons/vendor.py --find key vault         search those downloads
    python scripts/diagrams/icons/vendor.py --add shield=fluent:ic_fluent_shield_24_filled.svg
                                                                     add an icon to icons.yml and copy it
    python scripts/diagrams/icons/vendor.py azure=<Azure_Public_Service_Icons_Vnn.zip> entra=<Microsoft Entra architecture icons - ....zip> aws=<AWS Icon-package_MMDDYYYY.zip> \n        google-core=<core-products-icons.zip> google-category=<category-icons.zip>

A set whose download isn't given or in InBox/Icons/ keeps its committed files, which must
match icons.yml. icons.yml names each icon the diagrams use, per set (`name: path inside the zip`). This
copies those files, unmodified, to scripts/diagrams/icons/<set>/<name>.svg and writes
manifest.json (each download, its page, each file's source path and SHA-256). A card in a
diagram source names one with `icon: <name>`; names are unique across sets.

Each set's terms are in SETS and are copied into manifest.json. Microsoft's (the icon pages
on Microsoft Learn): "Microsoft permits the use of these icons in architectural diagrams,
training materials, or documentation." AWS's (the AWS Architecture Icons page): "We allow
customers and partners to use these toolkits and assets to create architecture diagrams."
Google Cloud's (its icon library page): "Here you can find the Google Cloud product icons you
need for your diagrams, technical documentation, and more." The workbook uses them only in its diagrams, unmodified.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LIBRARY = HERE.parents[2] / "InBox" / "Icons"
MICROSOFT_TERMS = ("Microsoft permits the use of these icons in architectural diagrams, training materials, or documentation. "
                   "You can copy, distribute, and display the icons only for the permitted use unless granted explicit permission by Microsoft. "
                   "Microsoft reserves all other rights.")
AWS_TERMS = ("We allow customers and partners to use these toolkits and assets to create architecture diagrams. "
             "You can also put icons in materials like whitepapers, presentations, data sheets, and posters.")
GOOGLE_TERMS = ("Welcome to the official library for Google Cloud product icons. "
                "Here you can find the Google Cloud product icons you need for your diagrams, technical documentation, and more.")
MIT_TERMS = "MIT License, Copyright (c) Microsoft Corporation. The license text is in the download."
# Not one of Microsoft's own icon downloads: a third party's collection. Its license file grants no rights to
# Microsoft's icons, and Microsoft's trademark guidelines require a license for the Microsoft 365 app icons.
CURATED_TERMS = ("Third-party collection (aidevme, after DamoBird365), CC BY 4.0 for the collection only. It grants no rights to "
                 "Microsoft's icons; check Microsoft's trademark guidelines before using one in the diagrams.")
SETS = {
    "azure": {"prefix": "Azure_Public_Service_Icons/Icons/", "page": "https://learn.microsoft.com/azure/architecture/icons/",
              "terms": MICROSOFT_TERMS, "library": "Azure_Public_Service_Icons_V*.zip"},
    "entra": {"prefix": "Microsoft Entra architecture icons - Oct 2023/", "page": "https://learn.microsoft.com/entra/architecture/architecture-icons",
              "terms": MICROSOFT_TERMS},
    "aws": {"prefix": "", "page": "https://aws.amazon.com/architecture/icons/", "terms": AWS_TERMS},
    "power-platform": {"prefix": "", "page": "https://learn.microsoft.com/power-platform/guidance/icons",
                       "terms": MICROSOFT_TERMS, "library": "Power-Platform-icons-scalable.zip"},
    "dynamics": {"prefix": "", "page": "https://learn.microsoft.com/dynamics365/get-started/icons",
                 "terms": MICROSOFT_TERMS, "library": "Dynamics-365-icons-scalable.zip"},
    "m365-content": {"prefix": "", "page": "https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates",
                     "terms": MICROSOFT_TERMS, "library": "2024-microsoft-365-content-icons.zip"},
    "fabric": {"prefix": "v6.1.0/package/dist/svg/", "page": "https://www.npmjs.com/package/@fabric-msft/svg-icons",
               "terms": MIT_TERMS, "library": "Icons.zip"},
    "fluent": {"prefix": "fluentui-system-icons-main/assets/", "page": "https://github.com/microsoft/fluentui-system-icons",
               "terms": MIT_TERMS, "library": "fluentui-system-icons-svg.zip"},
    "cloud-curated": {"prefix": "microsoft-cloud-product-icons-main/assets/", "page": "https://damobird365.github.io/microsoft-cloud-icons/",
                      "terms": CURATED_TERMS, "library": "microsoft-cloud-product-icons-main.zip"},
    # Google's 2025 icon system: unique icons for ~20 core products, one category icon for every other product.
    "google-core": {"prefix": "", "page": "https://cloud.google.com/icons", "terms": GOOGLE_TERMS},
    "google-category": {"prefix": "", "page": "https://cloud.google.com/icons", "terms": GOOGLE_TERMS},
}


def library_zips() -> dict[str, str]:
    """The downloads kept in InBox/Icons/, by set; the newest name wins."""
    found = {}
    for set_name, info in SETS.items():
        hits = sorted(LIBRARY.glob(info["library"])) if "library" in info else []
        if hits:
            found[set_name] = str(hits[-1])
    return found


def svg_paths(set_name: str, zip_path: str) -> list[str]:
    """Each SVG in a set's download, as icons.yml writes it (without the set's prefix)."""
    prefix = SETS[set_name]["prefix"]
    with zipfile.ZipFile(zip_path) as z:
        return sorted(n[len(prefix):] for n in z.namelist() if n.startswith(prefix) and n.lower().endswith(".svg"))


def find(words: list[str]) -> int:
    count = 0
    for set_name, zip_path in library_zips().items():
        for path in svg_paths(set_name, zip_path):
            text = re.sub(r"[-_ ]", "", path).lower()
            if all(re.sub(r"[-_ ]", "", w).lower() in text for w in words):
                print(f"{set_name}:{path}")
                count += 1
    print(f"{count} icon(s) found", file=sys.stderr)
    return 0 if count else 1


def add(spec: str, text: str) -> str:
    """The text of icons.yml with NAME=SET:PATH added; PATH may be just the file name if only one icon has it."""
    m = re.fullmatch(r"([a-z0-9-]+)=([a-z0-9-]+):(.+)", spec)
    if not m:
        sys.exit(f"--add {spec}: write it as name=set:path, the name in lowercase letters, digits and hyphens")
    name, set_name, path = m.groups()
    zips = library_zips()
    if set_name not in zips:
        sys.exit(f"--add {spec}: no download for {set_name!r} in InBox/Icons/ (there: {sorted(zips)})")
    paths = svg_paths(set_name, zips[set_name])
    hits = [p for p in paths if p == path] or [p for p in paths if p.rsplit("/", 1)[-1] == path]
    if len(hits) > 1:  # Azure's download repeats some icons in several folders
        with zipfile.ZipFile(zips[set_name]) as z:
            if len({z.read(SETS[set_name]["prefix"] + h) for h in hits}) == 1:
                hits = hits[:1]
    if len(hits) != 1:
        sys.exit(f"--add {spec}: {len(hits)} icons match" + "".join(f"\n  {h}" for h in hits[:10]))
    if any(name in icons for icons in yaml.safe_load(text).values()):
        sys.exit(f"--add {spec}: the name {name!r} is already used")
    line = f"  {name}: {json.dumps(hits[0]) if re.search(r': | #', hits[0]) else hits[0]}\n"
    if re.search(rf"(?m)^{set_name}:\n", text):
        text = re.sub(rf"(?m)^{set_name}:\n", lambda g: g.group(0) + line, text, count=1)
    else:
        text = text.rstrip("\n") + f"\n# {SETS[set_name]['page']}\n{set_name}:\n{line}"
    return text


def main(args: list[str]) -> int:
    if args[:1] == ["--find"]:
        return find(args[1:])
    if args[:1] == ["--add"]:
        if not args[1:]:
            sys.exit("--add: give at least one name=set:path")
        source = HERE / "icons.yml"
        text = source.read_text(encoding="utf-8")
        for spec in args[1:]:
            text = add(spec, text)
        source.write_text(text, encoding="utf-8", newline="\n")
        args = []
    want = yaml.safe_load((HERE / "icons.yml").read_text(encoding="utf-8"))
    given = dict(a.split("=", 1) for a in args)
    if set(given) - set(want):
        sys.exit(f"not a set in icons.yml: {sorted(set(given) - set(want))}")
    zips = {s: p for s, p in {**library_zips(), **given}.items() if s in want}
    names = [n for s in want.values() for n in s]
    if len(names) != len(set(names)):
        sys.exit("an icon name is used in two sets; names must be unique")
    old = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    files, downloads = {}, {}
    for set_name, icons in want.items():
        if set_name not in zips:
            kept = {f: m for f, m in old["files"].items() if f.startswith(set_name + "/")}
            if {f: m["source"] for f, m in kept.items()} != {f"{set_name}/{n}.svg": p for n, p in icons.items()}:
                sys.exit(f"{set_name}: icons.yml changed, so give its download ({set_name}=<zip>)")
            files.update(kept)
            downloads[set_name] = old["downloads"][set_name]
            continue
        z = zipfile.ZipFile(zips[set_name])
        inside = set(z.namelist())
        out = HERE / set_name
        out.mkdir(exist_ok=True)
        downloads[set_name] = {"download": Path(zips[set_name]).name, "documented_at": SETS[set_name]["page"],
                               "terms": SETS[set_name]["terms"]}
        for name, inner in sorted(icons.items()):
            full = SETS[set_name]["prefix"] + inner
            if full not in inside:
                sys.exit(f"{name}: {inner} isn't in {Path(zips[set_name]).name}")
            body = z.read(full)
            (out / f"{name}.svg").write_bytes(body)
            files[f"{set_name}/{name}.svg"] = {"source": inner, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}
        for stale in out.glob("*.svg"):
            if f"{set_name}/{stale.name}" not in files:
                stale.unlink()
    manifest = {
        "_comment": "Vendor architecture icons (Microsoft, AWS, Google Cloud), copied unmodified by vendor.py from the downloads named below. "
                    "Used only in the workbook's diagrams, as each vendor's icon terms (under downloads) permit. Never edit the SVGs; re-run vendor.py.",
        "downloads": downloads,
        "files": dict(sorted(files.items())),
    }
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(files)} icon(s) in {len(want)} set(s); {len(zips)} set(s) copied from their downloads")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
