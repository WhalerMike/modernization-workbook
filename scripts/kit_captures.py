#!/usr/bin/env python3
"""Capture what a developer workbook's Lab 1 really prints, for the chapter pages and the narrated tours.

Each chapter's "Lab 1" section runs against fixtures, so its commands can be run here exactly as a reader
types them. This script reads the command blocks of that section (```bash and ```powershell, and any
```text block CHAPTERS marks as commands) in order and runs them in a scratch copy of examples/, from the
folder the lab says to work in. A chapter's blocks share one shell per language, so a variable or a
`cd` in one step carries into the next, as it would for a reader. Each bash command line, and each
PowerShell statement, is echoed before its output:

  data/kit-captures/<workbook>/<NN>-<k>.txt     the commands ("$ " or "PS> " lines) and their output
  docs/<workbook folder>/captures/<NN>-<k>.png   the same, drawn as a terminal window (with --images)

With --pages, each chapter shows the PNG after the command block (and after the ```text block that follows
it, if any), between capture:begin and capture:end markers. When a command prints a Markdown file that holds
a table (`cat out/x/summary.md`, `Get-Content "$Run/x/metrics.md"`), the block also shows that file
formatted, under the image, so its tables read as tables rather than pipes; the review gate leaves those blocks out, as it
does the tour blocks, because they are the kit's own output, not reviewed prose. The tours put the same
captures on their Lab 1 slides (presentations/_build/devwb.js, element { terminal: "NN-k" }).

    python scripts/kit_captures.py ttm                # run the labs, write the captures
    python scripts/kit_captures.py ttm --images       # also draw the PNGs (needs Pillow and Consolas)
    python scripts/kit_captures.py ttm --pages        # also put the PNGs on the chapter pages
    python scripts/kit_captures.py ttm --check        # exit 1 when a capture no longer matches the kit
    python scripts/kit_captures.py ttm --check --ci   # the same, leaving out labs CHAPTERS marks local-only
    python scripts/kit_captures.py ttm --pages --saved  # place the committed captures, running nothing
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Each workbook's chapters and the kit its labs work in, unless a lab names another folder.
WORKBOOKS = {
    "ttm": ("docs/project-plans/developer-workbooks/ticket-to-machine", "examples/servicenow-sailpoint"),
    "pa": ("docs/project-plans/developer-workbooks/privileged-access", "examples/privileged-access"),
    "npi": ("docs/project-plans/developer-workbooks/non-person-identity", "examples/non-person-identity"),
    "pn": ("docs/project-plans/developer-workbooks/provider-notices", "examples/provider-notices"),
    "xdr": ("docs/project-plans/developer-workbooks/defender-xdr", "examples/defender-xdr"),
    "gsa": ("docs/project-plans/developer-workbooks/global-secure-access", "examples/global-secure-access"),
    "azs": ("docs/project-plans/developer-workbooks/azure-security", "examples/azure-security"),
    "dc": ("docs/project-plans/developer-workbooks/daily-checks", "examples/daily-checks-workbook"),
    "ip": ("docs/project-plans/developer-workbooks/information-protection", "examples/information-protection"),
    "sen": ("docs/project-plans/developer-workbooks/microsoft-sentinel", "examples/microsoft-sentinel"),
    "sts": ("docs/project-plans/developer-workbooks/security-tool-selection", "examples/security-tool-selection"),
    "sql": ("docs/project-plans/developer-workbooks/sql-server-identity", "examples/sql-server-identity"),
    "am": ("docs/project-plans/developer-workbooks/application-modernization", "examples/app-modernization"),
    "hr": ("docs/project-plans/developer-workbooks/hr-driven-identity", "examples/hr-lifecycle"),
    "ht": ("docs/project-plans/developer-workbooks/help-desk-automation", "examples/help-desk-automation"),
    "adm": ("docs/books/b19-developer-workbook", "examples"),
}
# Per chapter ("<workbook>-<NN>"): "cwd" overrides the lab's folder; "text" lists the ```text blocks of the
# lab (1-based among its text blocks) that are commands, and "text_lang" their shell; "skip" lists command
# blocks (by k) not to run; "copy" lists repository folders a lab's tests read, copied into the scratch
# copy beside examples/; "hidden" maps a block k to commands a step gives only in prose, run (unshown)
# just before it; "local" is the reason a lab can't run in CI (its captures are kept, not checked
# there); "off" is the reason a lab isn't captured at all; "edition": "5.1" runs its PowerShell blocks in
# Windows PowerShell 5.1, the edition the kit declares (see pwsh_exe).
CHAPTERS: dict[str, dict] = {
    "adm-03": {"cwd": "."},
    # Invoke-DrLibraryCheck diffs against git HEAD (the scratch copy isn't a repository); a test reads Book 03.
    "adm-04": {"skip": [3, 5], "copy": ["docs/books/b03-hr-identity"]},
    "adm-07": {"off": "needs Windows and three modules saved from the PowerShell Gallery"},
    "adm-08": {"off": "needs a Linux control node with ansible-core and collections from Ansible Galaxy"},
    # The AD retirement evidence kit declares Windows PowerShell 5.1 (on-premises Active Directory). Its packet is the
    # same bytes in PowerShell 7, but the console output isn't, so its captures are checked on Windows only.
    "adm-11": {"edition": "5.1"},
    # Labs whose bash steps work in the drift pipeline.
    "npi-10": {"lang_cwd": {"bash": "examples/drift-pipeline"}},
    "pa-08": {"lang_cwd": {"bash": "examples/drift-pipeline"}},
    # Building Application Modernization: Maven, the PostgreSQL binaries and npm packages download on
    # a first run, and a service lab takes minutes; captured locally, kept, not rerun in CI.
    **{f"am-0{n}": {"local": "needs Java 21 and Node.js 24, and downloads Maven artifacts and npm packages"} for n in range(1, 6)},
}
OUT = ROOT / "data" / "kit-captures"
# A run's results folder name: its UTC start, yyyy-MM-ddTHHmmssZ (docs/training's dated run folders).
RUN_CODE = re.compile(r"\b\d{4}-\d{2}-\d{2}T\d{6}Z\b")
GH = "https://github.com/WhalerMike/modernization-workbook/blob/main"
BEGIN = "<!-- capture:begin {} (generated by scripts/kit_captures.py; not part of the reviewed page) -->"
END = "<!-- capture:end -->"
# A block starts a line (indented like the list item it sits in) after a blank line and is followed
# by one blank line, so deleting it gives back the page byte for byte (scripts/source_watch/review_gate.py).
MARKED = re.compile(r"^( *)<!-- capture:begin[^\n]*-->\n(?:(?!<!-- capture:begin).)*?^\1<!-- capture:end -->\n\n", re.S | re.M)
BLOCK = re.compile(r"^( *)```(\w+)\n(.*?)^\1```", re.S | re.M)
GENERATED = re.compile(r"^( *)<!-- (capture|labs):begin[^\n]*-->\n.*?^\1<!-- \2:end -->\n", re.S | re.M)
LAB1 = re.compile(r"^## [^\n]*Lab 1[^\n]*\n", re.M)
WORK_IN = re.compile(r"(?:[Ww]orks? in|[Ff]rom) `(examples/[\w./-]+?)/?`")
MARK = "\x1e"           # starts a marker line in a shell's output
PROMPT = {"bash": "$ ", "powershell": "PS> "}
CONT = {"bash": "> ", "powershell": ">> "}
# A command that prints one Markdown file as it is, and a Markdown table's separator row.
SHOWS_MD = re.compile(r'^(?:\$|PS>) (?:cat|Get-Content) "?([^\s|"]+\.md)"?\s*$')
TABLE_RULE = re.compile(r"^\|[-:| ]+\|\s*$", re.M)
GUID_TEXT = re.compile(r"(?<![`\w-])([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})(?![`\w-])")


def lab_span(md: str) -> tuple[int, int] | None:
    m = LAB1.search(md)
    if not m:
        return None
    end = re.compile(r"^## ", re.M).search(md, m.end())
    return m.end(), end.start() if end else len(md)


def lab1(md: str) -> str:
    span = lab_span(md)
    return md[span[0]:span[1]] if span else ""


def commands(md: str, cfg: dict) -> list[tuple[int, str, str, re.Match]]:
    """The lab's command blocks in page order: (k, language, code, match). Positions are in md."""
    span = lab_span(md)
    if not span:
        return []
    # Generated blocks (the lab's "Every command" list, its captures) repeat or show commands; skip them.
    generated = [(m.start(), m.end()) for m in GENERATED.finditer(md)]
    out, k, t = [], 0, 0
    for b in BLOCK.finditer(md, *span):
        if any(s <= b.start() < e for s, e in generated):
            continue
        lang = b.group(2)
        if lang == "text":
            t += 1
            if t not in cfg.get("text", []):
                continue
            lang = cfg.get("text_lang", "bash")
        if lang not in PROMPT:
            continue
        k += 1
        if k in cfg.get("skip", []):
            continue
        code = "\n".join(l[len(b.group(1)):] if l.startswith(b.group(1)) else l for l in b.group(3).splitlines())
        out.append((k, lang, code, b))
    return out


def bash_lines(code: str) -> list[str]:
    """A bash block as logical command lines: backslash continuations joined, comment lines dropped."""
    out, cur = [], ""
    for l in code.splitlines():
        s = l.strip()
        if not cur and (not s or s.startswith("#")):
            continue
        if s.endswith("\\"):
            cur += s[:-1].rstrip() + " "
            continue
        out.append(cur + s)
        cur = ""
    if cur.strip():
        out.append(cur.strip())
    return out


# A backslash that follows a NetBIOS domain or a built-in account prefix belongs to an account name.
ACCOUNT = re.compile(r"(?:\b[A-Z][A-Z0-9-]{1,14}|\bNT SERVICE|\bNT AUTHORITY)\Z")


def clean(out: str, cwd: Path, root: Path) -> str:
    """One command's output, made stable: no timings, no scratch paths (the lab's folder becomes relative,
    the scratch copy's root "<scratch>"), and on Windows forward slashes."""
    out = out.replace("\r\n", "\n").rstrip("\n")
    # As a terminal shows it: colour codes dropped, and a line rewritten after a carriage return
    # (Pester's progress on Linux) shows only its last version.
    out = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", out)
    out = "\n".join(l.split("\r")[-1] for l in out.split("\n"))
    for d, to in ((root / "results", "C:/FMWLabs/results/"), (cwd, ""), (root, "<scratch>/")):
        for p in sorted({str(d), d.as_posix()}, key=len, reverse=True):
            out = out.replace(p + "\\", to).replace(p + "/", to).replace(p, to.rstrip("/") or ".")
    if os.name == "nt":
        # Path separators become "/", as Linux prints them; a Windows account name (CONTOSO\svc,
        # NT SERVICE\MSSQLSERVER) keeps its backslash, which Linux prints too.
        src = out
        out = re.sub(r"\\", lambda m: "\\" if ACCOUNT.search(src, 0, m.start()) else "/", src)
    out = RUN_CODE.sub("<run>", out)
    # pytest, node and Pester print their own timings; keep the counts, drop the times.
    out = re.sub(r" in \d+(?:\.\d+)?m?s\b(?: \(\d+:\d\d:\d\d\))?", "", out)    # pytest adds (h:mm:ss) past a minute
    out = re.sub(r"^(. duration_ms) [\d.]+$", r"\1 …", out, flags=re.M)
    out = re.sub(r" \(\d+(?:\.\d+)?ms\)$", "", out, flags=re.M)
    # Pester puts a file's timing on the file's line, or on a line of its own.
    out = re.sub(r"^(\[[+-]\] [^\n]*?) [\d.]+m?s \([\d.]+m?s\|[\d.]+m?s\)$", r"\1", out, flags=re.M)
    out = re.sub(r"^ *[\d.]+m?s \([\d.]+m?s\|[\d.]+m?s\)\n", "", out, flags=re.M)
    # A Python traceback as every version prints it: newer ones add the `python -c` source line and
    # ~~~^^^ markers under each call.
    out = re.sub(r'^(  File "<string>", line \d+, in <module>\n)    [^\n]*\n', r"\1", out, flags=re.M)
    out = re.sub(r"^ *[~^]+ *\n", "", out, flags=re.M)
    return "\n".join(l.rstrip() for l in out.split("\n")).strip("\n")


def fmw_map(root: Path) -> list[dict]:
    r"""Labs written for a reader's machine work in C:\FMWLabs: the kit zips unzipped there, and each run's
    results under C:\FMWLabs\results. In the scratch copy, a zip's folder is examples/ (a bundle) or
    examples/<kit>, and results is a folder beside examples/. Longest first, so a zip name wins over results."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_start_kit_zip as z
    pairs = {r"C:\FMWLabs\results": (root / "results").as_posix()}
    for kit in z.KITS:
        name = z.ZIP_NAMES.get(kit, kit)
        to = root / "examples" if kit in z.BUNDLES else root / "examples" / kit
        pairs["C:\\FMWLabs\\" + name] = to.as_posix()
    return [{"from": f, "to": to} for f, to in sorted(pairs.items(), key=lambda x: -len(x[0]))]


def env() -> dict:
    # Node before 23 prints TAP when its output isn't a terminal; the spec reporter is what a reader sees.
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", NO_COLOR="1", TERM="dumb",
                NODE_OPTIONS="--test-reporter=spec", __PY=sys.executable)


def bash_exe() -> str:
    git = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe"
    return str(git) if os.name == "nt" and git.exists() else "bash"   # never Windows' WSL launcher


def run_bash(blocks: list[tuple[int, str]], cwd: Path, root: Path) -> dict[int, list[tuple[str, str]]]:
    """Run bash blocks in one shell; per block, (command, output) pairs."""
    script, shown = ["exec 2>&1", "set +e", 'python() { "$__PY" "$@"; }', "export -f python"], []
    for k, code in blocks:
        for line in bash_lines(code):
            script += [f"printf '{MARK}%s\\n' {len(shown)}", line,
                       "__rc=$?; [ $__rc -ne 0 ] && printf '(exit code %d)\\n' $__rc"]
            shown.append((k, line))
    p = subprocess.run([bash_exe(), "-c", "\n".join(script)], cwd=cwd, capture_output=True, env=env())
    return split(p.stdout.decode("utf-8", "replace"), shown, cwd, root)


PS_DRIVER = r"""
$ErrorActionPreference = 'Continue'; $ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false); $OutputEncoding = [Console]::OutputEncoding
if ($PSVersionTable.PSVersion.Major -ge 7) { $PSStyle.OutputRendering = 'PlainText'; $ErrorView = 'ConciseView' }  # 7 only; Windows PowerShell 5.1 prints plain text
function python { & $env:__PY @args }
# Windows PowerShell 5.1 ships Pester 3; the labs need Pester 5 (see pester5()). Load the one found, so a
# capture doesn't depend on which module path the parent process passed down.
if ($env:__PESTER5) { Import-Module -Name $env:__PESTER5 -Force -ErrorAction Stop }
# A lab's C:\FMWLabs paths point at the scratch copy (see fmw_map); the statement is shown as written.
$__map = if ($env:__FMW_MAP) { @($env:__FMW_MAP | ConvertFrom-Json) } else { @() }
function __fmw([string]$t) {
  if (-not $__map.Count) { return $t }
  [regex]::Replace($t, 'C:\\FMWLabs\\[^"''\s]*', {
    param($m) $v = $m.Value
    foreach ($p in $__map) { if ($v.StartsWith($p.from, [StringComparison]::OrdinalIgnoreCase)) { $v = $p.to + $v.Substring($p.from.Length); break } }
    $v -replace '\\', '/' })
}
$__shown = 0
foreach ($__b in (Get-Content -Raw -LiteralPath $args[0] | ConvertFrom-Json)) {
  $__errs = $null
  $__ast = [System.Management.Automation.Language.Parser]::ParseInput($__b.code, [ref]$null, [ref]$__errs)
  foreach ($__st in $__ast.EndBlock.Statements) {
    "$([char]0x1e)$__shown $($__b.k)"
    "$([char]0x1e)SRC " + ($__st.Extent.Text -replace "`r?`n", [string][char]0x1f)
    $__shown++
    $global:LASTEXITCODE = 0
    # Tables at full width: where PowerShell would wrap a column differs between machines, and the
    # terminal images wrap long lines themselves.
    try { . ([scriptblock]::Create((__fmw $__st.Extent.Text))) *>&1 | Out-String -Width 1000 -Stream }
    # An error is one line, "Name: message", as a wide terminal shows it; otherwise PowerShell
    # wraps it to the console width, which differs between machines.
    catch {
      $__r = @($_ | Out-String -Width 200 -Stream | Where-Object { $_ })
      $__p = if ($__r.Count -and $__r[0] -match '^([^:]+): ') { $Matches[1] } else { 'Exception' }
      "${__p}: $(if ($_.ErrorDetails.Message) { $_.ErrorDetails.Message } else { $_.Exception.Message })"
    }
    if ($global:LASTEXITCODE) { "(exit code $global:LASTEXITCODE)" }
  }
}
"""


PESTER_MIN = "5.5.0"


def pester5(exe: str) -> str:
    """Pester.psd1 for Windows PowerShell 5.1, Pester 5.5.0 or later; "" for PowerShell 7, which finds its own.

    Windows ships Pester 3.4 in 5.1's module path. Pester 5 may be installed for 5.1 (Documents/WindowsPowerShell)
    or only for PowerShell 7 (Documents/PowerShell); Pester 5 runs in both editions, so either copy will do.
    Without this, a 5.1 capture passed or failed depending on whether its parent was PowerShell 7, whose
    PSModulePath a child powershell.exe inherits."""
    if exe != "powershell":
        return ""
    query = (f"Get-Module -ListAvailable -Name Pester | Where-Object Version -ge '{PESTER_MIN}' | "
             "Sort-Object Version -Descending | Select-Object -First 1 -ExpandProperty Path")
    for shell in ("powershell", "pwsh"):
        if not shutil.which(shell):
            continue
        p = subprocess.run([shell, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", query],
                           capture_output=True, text=True)
        path = p.stdout.strip()
        if path:
            return path
    raise SystemExit(f"kit captures: Windows PowerShell 5.1 labs need Pester {PESTER_MIN} or later, and none was found. "
                     f"In Windows PowerShell: Install-Module Pester -MinimumVersion {PESTER_MIN} -Scope CurrentUser -SkipPublisherCheck")


def run_pwsh(blocks: list[tuple[int, str]], cwd: Path, root: Path, exe: str = "pwsh") -> dict[int, list[tuple[str, str]]]:
    """Run PowerShell blocks in one session, statement by statement; per block, (statement, output) pairs.

    exe is "pwsh" (PowerShell 7) or "powershell" (Windows PowerShell 5.1, for kits that declare it)."""
    with tempfile.TemporaryDirectory() as tmp:
        driver, data = Path(tmp) / "driver.ps1", Path(tmp) / "blocks.json"
        driver.write_text(PS_DRIVER, encoding="utf-8")
        data.write_text(json.dumps([{"k": k, "code": c} for k, c in blocks]), encoding="utf-8")
        p = subprocess.run([exe, "-NoLogo", "-NoProfile", "-NonInteractive", "-File", str(driver), str(data)],
                           cwd=cwd, capture_output=True,
                           env=dict(env(), __FMW_MAP=json.dumps(fmw_map(root)), __PESTER5=pester5(exe)))
    text = (p.stdout + p.stderr).decode("utf-8", "replace").replace("\r\n", "\n")
    shown, parts, cur = [], [], None
    for line in text.split("\n"):
        if line.startswith(MARK + "SRC "):
            shown.append((cur, line[5:].replace("\x1f", "\n")))
        elif line.startswith(MARK):
            cur = int(line[1:].split()[1])
            parts.append([])
        elif parts:
            parts[-1].append(line)
    res: dict[int, list[tuple[str, str]]] = {}
    for (k, src), out in zip(shown, parts):
        res.setdefault(k, []).append((src, clean("\n".join(out), cwd, root)))
    return res


def split(text: str, shown: list[tuple[int, str]], cwd: Path, root: Path) -> dict[int, list[tuple[str, str]]]:
    parts: dict[int, list[str]] = {}
    cur = None
    for line in text.replace("\r\n", "\n").split("\n"):
        if line.startswith(MARK) and line[1:].strip().isdigit():
            cur = int(line[1:])
            parts[cur] = []
        elif cur is not None:
            parts[cur].append(line)
    res: dict[int, list[tuple[str, str]]] = {}
    for i, (k, line) in enumerate(shown):
        res.setdefault(k, []).append((line, clean("\n".join(parts.get(i, [])), cwd, root)))
    return res


def render(lang: str, pairs: list[tuple[str, str]]) -> str:
    text = []
    for src, out in pairs:
        lines = src.split("\n")
        text.append(PROMPT[lang] + lines[0])
        text += [CONT[lang] + l for l in lines[1:]]
        if out:
            text.append(out)
    return "\n".join(text) + "\n"


def pwsh_exe(cfg: dict) -> str | None:
    """The PowerShell a lab runs in: the edition its kit declares. "edition": "5.1" (an on-premises kit, such as
    the Active Directory ones) runs in Windows PowerShell, and None where there is none (the Linux runner): the
    two editions format objects and Pester's summary differently, so a 5.1 capture is checked only on Windows."""
    if cfg.get("edition") == "5.1":
        return "powershell" if shutil.which("powershell") else None
    return "pwsh"


def chapter_cfg(wb: str, nn: str) -> dict:
    return CHAPTERS.get(f"{wb}-{nn}", {})


def lab_dir(wb: str, md: str, cfg: dict) -> str:
    if "cwd" in cfg:
        return cfg["cwd"]
    m = WORK_IN.search(lab1(md))
    return m.group(1) if m else WORKBOOKS[wb][1]


def run_lab(wb: str, nn: str, root: Path) -> list[tuple[int, str, list[tuple[str, str]]]]:
    """Run one chapter's lab in the scratch copy under root: (k, language, (command, output) pairs)."""
    page = next((ROOT / WORKBOOKS[wb][0]).glob(f"{nn}-*.md"))
    md, cfg = page.read_text(encoding="utf-8"), chapter_cfg(wb, nn)
    cmds = commands(md, cfg)
    results: dict[int, list[tuple[str, str]]] = {}
    # A chapter's blocks run in one shell per language, the language of its first block first.
    for lang in dict.fromkeys(c[1] for c in cmds):
        cwd = root / cfg.get("lang_cwd", {}).get(lang, lab_dir(wb, md, cfg))
        mine = []
        for k, l, code, _ in cmds:
            if l == lang:
                if k in cfg.get("hidden", {}):
                    mine.append((0, cfg["hidden"][k]))    # block 0's output isn't shown
                mine.append((k, code))
        if lang == "bash":
            results.update(run_bash(mine, cwd, root))
        else:
            results.update(run_pwsh(mine, cwd, root, pwsh_exe(cfg)))
    return [(k, lang, results.get(k, [])) for k, lang, _, _ in cmds]


def capture(wb: str, ci: bool = False) -> dict[str, str]:
    docs, _ = WORKBOOKS[wb]
    found = {}
    for page in sorted((ROOT / docs).glob("[0-9][0-9]-*.md")):
        nn = page.name[:2]
        cfg = chapter_cfg(wb, nn)
        if cfg.get("off") or (ci and cfg.get("local")) or not commands(page.read_text(encoding="utf-8"), cfg):
            continue
        if pwsh_exe(cfg) is None:
            # Kept, not checked here: the lab runs in Windows PowerShell 5.1, which this machine doesn't have.
            found.update({f.stem: f.read_bytes().decode("utf-8") for f in sorted((OUT / wb).glob(f"{nn}-*.txt"))})
            print(f"kit captures: {wb}-{nn} runs in Windows PowerShell 5.1, not on this machine; its captures are kept", file=sys.stderr)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "examples", root / "examples", ignore=shutil.ignore_patterns(
                "out", "__pycache__", ".pytest_cache", "node_modules", "target", ".gradle"))
            for extra in cfg.get("copy", []):          # repository files a lab's tests read
                shutil.copytree(ROOT / extra, root / extra)
            for before in cfg.get("needs", []):
                run_lab(wb, before, root)
            for k, lang, pairs in run_lab(wb, nn, root):
                found[f"{nn}-{k}"] = render(lang, pairs)
    return found


def is_command(l: str) -> bool:
    return l.startswith(("$ ", "PS> ", ">> ", "> "))


def wrapped(text: str, width: int = 100) -> list[str]:
    """The capture's lines as a 100-column window shows them: long commands broken at spaces into
    continuation lines, long output wrapped."""
    lines = []
    for l in text.rstrip("\n").split("\n"):
        if len(l) <= width:
            lines.append(l)
            continue
        if not is_command(l):
            # Output wraps as a terminal window this wide would wrap it.
            lines += [l[i:i + width] for i in range(0, len(l), width)]
            continue
        cur, bash = "", l.startswith("$ ")
        for w in l.split(" "):
            if cur and len(cur) + 1 + len(w) > width - 2:
                lines.append(cur + (" \\" if bash else ""))
                cur = "    " + w
            else:
                cur = f"{cur} {w}" if cur else w
        lines.append(cur)
    return lines


def printed_markdown(text: str) -> list[tuple[str, str]]:
    """The Markdown files a capture prints whole (cat or Get-Content), by name, when they hold a table."""
    lines, found = text.split("\n"), []
    for i, line in enumerate(lines):
        m = SHOWS_MD.match(line)
        if not m:
            continue
        out = []
        for nxt in lines[i + 1:]:
            if is_command(nxt) or nxt.startswith("(exit code"):
                break
            out.append(nxt)
        body = "\n".join(out).strip("\n")
        if TABLE_RULE.search(body):
            found.append((m.group(1).rsplit("/", 1)[-1], body))
    return found


def formatted(name: str, body: str, ind: str) -> str:
    """A printed Markdown file as a callout on the page. Its headings become bold lines, so they
    don't enter the page's own outline."""
    rows = []
    for line in body.split("\n"):
        h = re.match(r"^#{1,6} +(.*)$", line)
        # IDs read as code, as everywhere else in the workbook (scripts/check_identifiers.py).
        line = GUID_TEXT.sub(r"`\1`", line)
        rows.append(f"**{h.group(1)}**" if h else line)
    inner = "\n".join(f"{ind}{r}" if r else "" for r in rows)
    return (f'{ind}::: {{.callout-note title="{name}, formatted"}}\n'
            f"{inner}\n{ind}:::\n\n")


def place(md: str, wb: str, nn: str, found: dict[str, str]) -> str:
    """The chapter with each Lab 1 command block followed by its capture."""
    md = MARKED.sub("", md)
    span = lab_span(md)
    if not span:
        return md
    cmds = {b.start(): k for k, _, _, b in commands(md, chapter_cfg(wb, nn))}
    spots, last = [], None
    for b in BLOCK.finditer(md, *span):
        if b.start() in cmds:
            last = (cmds[b.start()], b.group(1), b.end())
            spots.append(last)
        elif b.group(2) == "text" and last and md[last[2]:b.start()].strip() == "":
            spots[-1] = (last[0], last[1], b.end())   # a ```text block right after the command: go after it
            last = None
    for k, ind, pos in reversed(spots):
        key = f"{nn}-{k}"
        if key not in found:
            continue
        first = found[key].split("\n", 1)[0].split(" ", 1)[1]
        cmd = (first if len(first) <= 80 else first[:77] + "…").replace('"', "'")
        block = (f"{ind}{BEGIN.format(key)}\n\n"
                 f"{ind}![What the terminal shows, run on the kit's fixtures "
                 f"([the same output as text]({GH}/data/kit-captures/{wb}/{key}.txt))](captures/{key}.png)"
                 "{.lightbox "
                 f'fig-alt="Terminal window showing {cmd} and what it printed"}}\n\n'
                 + "".join(formatted(name, body, ind) for name, body in printed_markdown(found[key]))
                 + f"{ind}{END}\n\n")
        pos = md.index("\n", pos) + 1
        assert md[pos:pos + 1] == "\n", f"{key}: a capture goes after a blank line"
        pos += 1
        md = md[:pos] + block + md[pos:]
    return md


def draw(text: str, path: Path, title: str = "") -> None:
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("consola.ttf", 26)
    bold = ImageFont.truetype("consolab.ttf", 26)
    lines = wrapped(text)
    cw = font.getlength("M")
    lh = 34
    pad, bar = 28, 46
    width = int(max(len(l) for l in lines) * cw + 2 * pad)
    height = bar + pad + len(lines) * lh + pad - 8
    img = Image.new("RGB", (max(width, 900), height), "#0F172A")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, bar], fill="#1E293B")
    for i, c in enumerate(("#F87171", "#FBBF24", "#34D399")):
        d.ellipse([18 + i * 30, 15, 34 + i * 30, 31], fill=c)
    if title:
        d.text((img.width // 2, bar // 2), title, font=font, fill="#94A3B8", anchor="mm")
    y = bar + pad
    command = False
    for l in lines:
        command = is_command(l) or (command and l.startswith("    "))
        prompt = next((p for p in ("PS> ", ">> ", "$ ", "> ") if l.startswith(p)), "")
        if prompt:
            d.text((pad, y), prompt, font=bold, fill="#5EEAD4")
            d.text((pad + len(prompt) * cw, y), l[len(prompt):], font=bold, fill="#F8FAFC")
        elif command:
            d.text((pad, y), l, font=bold, fill="#F8FAFC")
        else:
            d.text((pad, y), l, font=font, fill="#94A3B8" if l.startswith("(exit code") else "#E2E8F0")
        y += lh
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, optimize=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("workbook", choices=sorted(WORKBOOKS))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--ci", action="store_true", help="leave out the labs CHAPTERS marks local-only")
    ap.add_argument("--images", action="store_true")
    ap.add_argument("--pages", action="store_true")
    ap.add_argument("--saved", action="store_true",
                    help="with --pages: place the committed captures (data/kit-captures) without running the labs")
    a = ap.parse_args()
    if a.saved:
        if not a.pages or a.check or a.images:
            ap.error("--saved goes with --pages only")
        docs = ROOT / WORKBOOKS[a.workbook][0]
        found = {f.stem: f.read_bytes().decode("utf-8") for f in sorted((OUT / a.workbook).glob("*.txt"))}
        for page in sorted(docs.glob("[0-9][0-9]-*.md")):
            md = page.read_bytes().decode("utf-8")
            new = place(md, a.workbook, page.name[:2], found)
            if new != md:
                page.write_bytes(new.encode("utf-8"))
                print(f"placed the captures on {page.relative_to(ROOT).as_posix()}")
        return 0
    found = capture(a.workbook, a.ci)
    folder = OUT / a.workbook
    stale = [k for k, t in found.items() if not (folder / f"{k}.txt").exists() or (folder / f"{k}.txt").read_text(encoding="utf-8") != t]
    if a.check:
        if stale:
            print("kit captures: no longer what the kit prints: " + ", ".join(stale), file=sys.stderr)
            import difflib
            for k in stale:     # what changed, so a CI log shows it
                old = (folder / f"{k}.txt").read_bytes().decode("utf-8").split("\n") if (folder / f"{k}.txt").exists() else []
                diff = list(difflib.unified_diff([repr(l) for l in old], [repr(l) for l in found[k].split("\n")],
                                                 f"committed {k}", f"now {k}", n=1, lineterm=""))
                print("\n".join(diff[:40]), file=sys.stderr)
            return 1
        print(f"kit captures: {len(found)} match the kit")
        return 0
    folder.mkdir(parents=True, exist_ok=True)
    docs = ROOT / WORKBOOKS[a.workbook][0]
    for k, t in found.items():
        (folder / f"{k}.txt").write_bytes(t.encode("utf-8"))
        if a.images:
            md = next(docs.glob(f"{k[:2]}-*.md")).read_text(encoding="utf-8")
            draw(t, docs / "captures" / f"{k}.png", f"{lab_dir(a.workbook, md, chapter_cfg(a.workbook, k[:2]))}  ·  fixture data")
    if a.pages:
        for page in sorted(docs.glob("[0-9][0-9]-*.md")):
            md = page.read_bytes().decode("utf-8")
            new = place(md, a.workbook, page.name[:2], found)
            if new != md:
                page.write_bytes(new.encode("utf-8"))
    print(f"kit captures: {len(found)} captured, {len(stale)} changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
