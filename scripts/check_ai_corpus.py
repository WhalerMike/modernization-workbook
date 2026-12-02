#!/usr/bin/env python3
"""Check the AI guide's data files: every path they name exists.

    python scripts/check_ai_corpus.py

data/ai/corpus-map.yml routes questions to pages, and data/ai/test-questions.yml
lists the pages a good answer to each AI reasoning test draws on (both are
described in AI-GUIDE.md). A renamed or deleted page would leave them pointing
nowhere, so this fails when:

- a path in either file doesn't exist in the repository;
- a test names a route the corpus map doesn't have, or a scoring element that
  isn't in the test file's `elements` list;
- a route or test id appears twice.

Exit 0 when clean, 1 with one line per problem. Needs PyYAML, which the site
build already installs. `--check` is accepted for symmetry with the other
checks and changes nothing: the script never writes.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
CORPUS = Path("data/ai/corpus-map.yml")
TESTS = Path("data/ai/test-questions.yml")
LAYERS = ("start", "books", "implement", "evidence")


def load(root: Path, rel: Path) -> dict:
    data = yaml.safe_load((root / rel).read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise SystemExit(f"{rel.as_posix()}: not a mapping")
    return data


def problems(root: Path = REPO) -> list[str]:
    out: list[str] = []
    corpus, tests = load(root, CORPUS), load(root, TESTS)

    def path_ok(where: str, value: object) -> None:
        if not isinstance(value, str) or not value:
            out.append(f"{where}: not a path: {value!r}")
        elif not (root / value).is_file():
            out.append(f"{where}: no such file: {value}")

    routes: set[str] = set()
    for i, r in enumerate(corpus.get("routes") or []):
        rid = str(r.get("id") or f"#{i + 1}")
        where = f"{CORPUS.as_posix()} route {rid}"
        if rid in routes:
            out.append(f"{where}: id used twice")
        routes.add(rid)
        if not r.get("question"):
            out.append(f"{where}: no question")
        if not r.get("start"):
            out.append(f"{where}: no start page")
        for layer in LAYERS:
            for p in r.get(layer) or []:
                path_ok(f"{where} {layer}", p)
    if not routes:
        out.append(f"{CORPUS.as_posix()}: no routes")

    elements = set((tests.get("elements") or {}).keys())
    ids: set[str] = set()
    for i, t in enumerate(tests.get("tests") or []):
        tid = str(t.get("id") or f"#{i + 1}")
        where = f"{TESTS.as_posix()} test {tid}"
        if tid in ids:
            out.append(f"{where}: id used twice")
        ids.add(tid)
        if not t.get("question"):
            out.append(f"{where}: no question")
        if t.get("route") not in routes:
            out.append(f"{where}: route {t.get('route')!r} isn't in {CORPUS.as_posix()}")
        for p in t.get("pages") or []:
            path_ok(f"{where} pages", p)
        for e in t.get("elements") or []:
            if e not in elements:
                out.append(f"{where}: unknown scoring element {e!r}")
    if not ids:
        out.append(f"{TESTS.as_posix()}: no tests")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="the default: report problems, write nothing")
    ap.parse_args(argv)
    found = problems()
    for line in found:
        print(line)
    if found:
        print(f"check_ai_corpus: {len(found)} problem(s)", file=sys.stderr)
        return 1
    print("check_ai_corpus: every path in data/ai/ exists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
