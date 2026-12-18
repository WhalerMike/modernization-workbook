#!/usr/bin/env python3
"""Build downloads/<kit>.zip from examples/<kit> (default: the Start Kit).

Book 00 Chapter 08 and Book 06 Runbook R02 link the Start Kit as a download, and Book 15
Chapter 13 links the Copilot agent pack (--kit copilot-agent-pack), and Book 18 Chapter 08
the application modernization reference implementation (--kit app-modernization), and the
Ansible companion guide links its example playbooks (--kit ansible, published as ansible-examples.zip),
and the track implementation guides link the validation kit (--kit validation-kit).
The developer workbook Building the Attribute-Driven Migration links the code its nine
chapters build on (--kit attribute-driven-migration-code), a bundle of several examples
folders rather than one: see BUNDLES. The other developer workbooks and the Microsoft
Automation learning path have their own bundles (ticket-to-machine-code and the rest), the
Ticket-to-Machine task catalog guide links its pack (ticket-to-machine-task-catalog: the catalog
kit with the finding contract it reads), and the Downloads page links every kit, Cisco SD-WAN included, and the distribution point
consolidation guides link theirs (--kit dp-consolidation), and the provider notices guide its kit
(--kit provider-notices-code: the kit with the finding contract its router mirrors), and the Zero Trust
Assessment guide and learning path the results kit (--kit zta-results), the Global Secure Access
workbook its kit (--kit global-secure-access-code), the Azure Security Engineering guide and its
developer workbook their kit (--kit azure-security-code), and the Defender XDR guide and developer
workbook the Defender XDR kit (--kit defender-xdr-code), and the Daily Checks Dashboard guide and
developer workbook the daily checks workbook kit (--kit daily-checks-workbook-code), and
the platform host guide its interface check (--kit platform-host-code), and
Building SQL Server Identity its kit (--kit sql-server-identity-code), and the
managed service account request guide its pack (--kit msa-request-pack: the forms and checker with
the Non-Person Identity kit's Chapter 12 module), and the Downloads page offers every kit in one
zip (--kit all-kits, published as fmw-all-kits.zip: every examples folder once, with
fmw-kit-layout.json at its top saying which of those folders make up each kit zip, so the Downloads
page's unzip command lays out the labs folder the same from it as from the kit zips).
This packs the folder as
it is in the repository, scripts, README, fixtures and tests, at the top of the zip, with
no folder of the zip's own name around it (a bundle's top level is its examples folders):
unzipped into a folder named after the zip, as Windows' Extract All suggests, the path
doesn't repeat the zip's name. The archive is reproducible: entries are sorted, timestamps fixed and
line endings left as committed, so the same commit always gives the same bytes.

Every script, code and data file also gets a plain-text copy beside it, named with .txt
added (Get-Thing.ps1 -> Get-Thing.ps1.txt), because Microsoft 365 Copilot and some mail
systems refuse to take .ps1, .py and similar files. Files under a tests' fixtures folder get no
copy: they are data the tests read, and some tests compare a fixture folder with its manifest. The copies are made here, not
committed, so they can't drift from the originals.

Usage: python3 scripts/build_start_kit_zip.py [--kit start-kit] [--out _site/downloads]
Default output directory: _site/downloads (the site's /downloads/ URL).
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KITS = ("start-kit", "copilot-agent-pack", "app-modernization", "ansible", "validation-kit",
        "attribute-driven-migration-code", "ticket-to-machine-code", "hr-driven-identity-code",
        "privileged-access-code", "non-person-identity-code", "microsoft-automation-code",
        "cisco-sdwan", "ticket-to-machine-task-catalog", "dp-consolidation", "provider-notices-code",
        "zta-results", "cyber-hygiene", "global-secure-access-code", "azure-security-code", "defender-xdr-code",
        "daily-checks-workbook-code", "information-protection-code", "security-tool-selection-code",
    "microsoft-sentinel-code",
        "sql-server-identity-code", "msa-request-pack", "platform-host-code", "estate-inventory-code", "help-desk-automation", "ad-retirement-evidence", "app-retirement", "all-kits")
# Kits packed from several examples folders, each kept under its own path, instead of
# from examples/<kit>. The Attribute-Driven Migration developer workbook's chapters 01-11
# build on these folders and the Microsoft samples pinned under third_party/.
BUNDLES = {
    "attribute-driven-migration-code": (
        "hcm-entra", "ms-automation", "validation-kit", "dynamic-rules", "lifecycle-extensions",
        "group-policy-as-code", "machine-configuration", "ansible", "drift-pipeline", "ad-retirement-evidence",
        "lab-tools",
        "third_party/csv2scim", "third_party/msgraph-snippets-python",
        "third_party/lifecycle-workflows-logic-app",
        "third_party/mggraph-intune-samples", "third_party/guest-configuration-samples",
        "third_party/azure-arc-role", "third_party/azure-login-action",
        "third_party/azure-login-oidc-sample",
    ),
    # The other developer workbooks and the Microsoft Automation learning path: each workbook's
    # kits, the shared drift pipeline and validation kit its chapters use, the lab tools its labs
    # import (examples/lab-tools), and the Microsoft pages and samples those kits read from third_party/.
    "ticket-to-machine-code": ("servicenow-sailpoint",),
    "hr-driven-identity-code": (
        "hr-lifecycle", "hcm-entra", "lifecycle-extensions", "dynamic-rules", "drift-pipeline",
        "validation-kit", "lab-tools", "third_party/csv2scim",
        "third_party/lifecycle-workflows-logic-app", "third_party/azure-login-action",
        "third_party/azure-login-oidc-sample",
    ),
    "privileged-access-code": (
        "privileged-access", "drift-pipeline", "validation-kit", "lab-tools", "third_party/azure-pim-rest-examples",
        "third_party/conditional-access-template-page", "third_party/entra-emergency-access-page",
        "third_party/entra-pim-audit-page", "third_party/entra-role-assignments-page",
        "third_party/graph-access-reviews-roles-tutorial", "third_party/graph-pim-for-groups-pages",
        "third_party/graph-pim-rules-pages", "third_party/azure-login-action",
        "third_party/azure-login-oidc-sample",
    ),
    "non-person-identity-code": (
        "non-person-identity", "drift-pipeline", "validation-kit", "lab-tools", "third_party/az-keyvault-certificate-help",
        "third_party/entra-agent-id-pages", "third_party/entra-app-credentials-export-page",
        "third_party/entra-app-management-policies-page", "third_party/entra-review-app-permissions-page",
        "third_party/entra-service-account-choice-pages", "third_party/entra-service-account-pages",
        "third_party/entra-wif-create-trust-pages", "third_party/entra-workload-identity-ca-page",
        "third_party/graph-agent-id-api-pages", "third_party/graph-app-credential-policy-pages",
        "third_party/graph-applications-tutorial-page", "third_party/graph-fic-create-page",
        "third_party/msi-fic-rest-examples", "third_party/sentinel-app-credential-rule",
        "third_party/windows-server-msa-pages", "third_party/azure-login-action",
        "third_party/azure-login-oidc-sample",
        # The finding contract the managed service account standard's payloads follow (a test reads it).
        "servicenow-sailpoint/clients/python",
    ),
    "microsoft-automation-code": ("ms-automation", "third_party/msgraph-snippets-python"),
    # The task catalog pack: the workbook and its checker, with the integration kit's clients
    # folder, because check_catalog.py reads its vocabulary from finding_contract.py there.
    "ticket-to-machine-task-catalog": ("ttm-task-catalog", "servicenow-sailpoint/clients/python"),
    # The provider notices kit, with the finding contract its router mirrors (a test reads it).
    "provider-notices-code": ("provider-notices", "servicenow-sailpoint/clients/python", "lab-tools"),
    # The Global Secure Access kit (Building Global Secure Access).
    "global-secure-access-code": ("global-secure-access",),
    # The Azure security kit behind Building Azure Security.
    "azure-security-code": ("azure-security",),
    # The Defender XDR kit, with the Zero Trust Assessment results kit's configuration: its exposure
    # check records Security Exposure Management with that kit's normalized result (a test reads it).
    "defender-xdr-code": ("defender-xdr", "zta-results/config"),
    # The daily checks workbook kit (Building the Daily Checks Workbook).
    "daily-checks-workbook-code": ("daily-checks-workbook",),
    # The information protection kit (Building Information Protection).
    "information-protection-code": ("information-protection",),
    # The Microsoft Sentinel kit (Building Microsoft Sentinel).
    "microsoft-sentinel-code": ("microsoft-sentinel",),
    # The security tool selection kit (Building Security Tool Selection).
    "security-tool-selection-code": ("security-tool-selection",),
    # The platform host's interface check and lab build (The Platform Host: An Implementation Guide).
    "platform-host-code": ("platform-host",),
    # The SQL Server identity kit (Building SQL Server Identity, Book 06).
    "sql-server-identity-code": ("sql-server-identity",),
    # The managed service account request pack: the forms and checker, with the Chapter 12 module the checker calls.
    "msa-request-pack": ("msa-request-pack", "non-person-identity/powershell/NpiGmsaStandard", "non-person-identity/powershell/NpiCore"),
    # The estate inventory: one unattended run of the Start Kit, the non-person identity and privileged
    # access inventories and the validation kit, which it finds beside itself; with the finding
    # contract the non-person identity kit reads (a test reads it).
    "estate-inventory-code": ("estate-inventory", "start-kit", "non-person-identity", "privileged-access", "validation-kit",
                              "servicenow-sailpoint/clients/python"),
}
# Kits whose download name differs from their folder name.
# Every kit in one zip: every examples folder once, under its own name. Each kit zip above is
# built from some of these folders, so this holds all of them with nothing repeated.
BUNDLES["all-kits"] = tuple(sorted(d.name for d in (REPO / "examples").iterdir() if d.is_dir()))
ZIP_NAMES = {"ansible": "ansible-examples", "all-kits": "fmw-all-kits"}
# Files that must stay executable once extracted, beyond shell scripts: Ansible runs an
# inventory script only if it has the execute bit.
EXECUTABLES = {"ansible": {"inventory/cmdb_inventory.py"},
               "attribute-driven-migration-code": {"ansible/inventory/cmdb_inventory.py"},
               "all-kits": {"ansible/inventory/cmdb_inventory.py"}}
# In the all-kits zip only: which of its folders make up each kit zip (kit_layout).
LAYOUT_FILE = "fmw-kit-layout.json"
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
SKIP_PARTS = {"__pycache__", ".pytest_cache", "node_modules", "target", "dist", "reports"}
# Windows can't create these names, so a file called one would break extraction there.
RESERVED = {"con", "prn", "aux", "nul"} | {f"com{i}" for i in range(1, 10)} | {f"lpt{i}" for i in range(1, 10)}
# Files that get a .txt copy: scripts, code, configuration and data.
TXT_COPY = {
    ".ps1", ".psm1", ".psd1", ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".java",
    ".sql", ".sh", ".cmd", ".bat", ".json", ".xml", ".yml", ".yaml", ".csv", ".toml",
    ".properties", ".ini", ".cfg", ".gradle", ".html", ".css", ".conf", ".example",
}
TXT_COPY_NAMES = {"mvnw", "Dockerfile"}


def kit_files(kit: Path, base: Path | None = None) -> list[Path]:
    """Files under kit; reserved names are checked on the path relative to base (default kit)."""
    base = base or kit
    files = []
    for path in sorted(kit.rglob("*")):
        if not path.is_file() or SKIP_PARTS.intersection(path.parts):
            continue
        for part in path.relative_to(base).parts:
            if part.split(".")[0].lower() in RESERVED:
                raise SystemExit(f"Reserved Windows file name in the kit: {path.relative_to(REPO)}")
        files.append(path)
    return files


def needs_copy(path: Path) -> bool:
    # Test fixtures are data the kit's tests read, not files a reader mails: a .txt copy beside them
    # breaks the tests that compare a fixture folder with its manifest (drift-pipeline's evidence runs).
    if "fixtures" in path.parts:
        return False
    return path.suffix.lower() in TXT_COPY or path.name in TXT_COPY_NAMES


def entries(kit: Path, files: list[Path]) -> list[tuple[str, Path]]:
    """Archive names (relative to the kit) and their sources, with the .txt copies."""
    out = []
    for path in files:
        rel = path.relative_to(kit).as_posix()
        out.append((rel, path))
        if needs_copy(path):
            if path.with_name(path.name + ".txt").exists():
                raise SystemExit(f"Committed .txt copy would collide: {path.relative_to(REPO)}.txt")
            out.append((rel + ".txt", path))
    return sorted(out)


def kit_layout() -> dict[str, dict[str, object]]:
    """Each kit zip as folders of the all-kits zip, so unzipping that one zip can lay out
    C:\\FMWLabs\\<zip name> for every kit exactly as the kit's own zip does.

    {"start-kit": {"contents": "start-kit"}}: the zip holds that folder's contents at its top.
    {"defender-xdr-code": {"folders": ["defender-xdr", "zta-results/config"]}}: the zip holds
    those folders, each at the same path."""
    layout: dict[str, dict[str, object]] = {}
    for kit in KITS:
        if kit == "all-kits":
            continue
        zip_name = ZIP_NAMES.get(kit, kit)
        layout[zip_name] = {"folders": list(BUNDLES[kit])} if kit in BUNDLES else {"contents": kit}
    return layout


def build(out_dir: Path, name: str = "start-kit") -> Path:
    if name in BUNDLES:
        kit = REPO / "examples"
        files = []
        for folder in BUNDLES[name]:
            part = kit_files(kit / folder, base=kit)
            if not part:
                raise SystemExit(f"No files under examples/{folder}")
            files += part
    else:
        kit = REPO / "examples" / name
        files = kit_files(kit)
    if not files:
        raise SystemExit(f"No files under {kit.relative_to(REPO)}")
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_name = ZIP_NAMES.get(name, name)
    target = out_dir / f"{zip_name}.zip"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        if name == "all-kits":
            info = zipfile.ZipInfo(LAYOUT_FILE, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, json.dumps(kit_layout(), indent=1, sort_keys=True) + "\n")
        for rel, path in entries(kit, files):
            info = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            # Keep shell scripts such as mvnw runnable on Linux and macOS.
            executable = not rel.endswith(".txt") and (
                path.name == "mvnw" or path.suffix == ".sh" or rel in EXECUTABLES.get(name, set())
            )
            info.external_attr = (0o755 if executable else 0o644) << 16
            zf.writestr(info, path.read_bytes())
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    copies = sum(1 for path in files if needs_copy(path))
    print(f"{zip_name}: {len(files)} files and {copies} .txt copies -> {target} (sha256 {digest})")
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=REPO / "_site" / "downloads", help="output directory")
    parser.add_argument("--kit", choices=KITS, default="start-kit", help="folder under examples/")
    args = parser.parse_args(argv)
    build(args.out, args.kit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
