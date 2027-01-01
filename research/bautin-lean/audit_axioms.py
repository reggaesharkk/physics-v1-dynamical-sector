#!/usr/bin/env python3
"""Verify BautinLean contains no escape tokens and only standard Lean axioms.

Usage:
    python3 research/bautin-lean/audit_axioms.py [--build-log FILE]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE / "BautinLean"

FORBIDDEN_TOKENS = re.compile(
    r"\b(sorry|admit|axiom|unsafe|implemented_by|extern|native_decide|partial)\b"
)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
AXIOM_LINE = re.compile(r"'([^']+)' depends on axioms: \[([^\]]*)\]")
NO_AXIOM_LINE = re.compile(r"'([^']+)' does not depend on any axioms")


def strip_comments(text: str) -> str:
    # Remove block comments /- ... -/ and line comments -- ...
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    return text


def check_sources() -> int:
    lean_files = sorted(PKG.glob("*.lean"))
    if not lean_files:
        print("FAIL: no .lean files found under BautinLean/", file=sys.stderr)
        return 1
    bad = 0
    for path in lean_files:
        code = strip_comments(path.read_text(encoding="utf-8"))
        for lineno, line in enumerate(code.splitlines(), 1):
            m = FORBIDDEN_TOKENS.search(line)
            if m:
                print(f"FAIL: forbidden token '{m.group(1)}' in {path.name}:{lineno}", file=sys.stderr)
                bad += 1
    if bad:
        return 1
    print(f"Source scan PASS: {len(lean_files)} Lean files, 0 forbidden tokens")
    return 0


def check_axioms(log_text: str) -> int:
    # Rejoin wrapped axiom lists (Lean wraps long lists across lines)
    joined = re.sub(r",\n\s+", ", ", log_text)
    found = 0
    bad = 0
    for m in NO_AXIOM_LINE.finditer(joined):
        found += 1
    for m in AXIOM_LINE.finditer(joined):
        found += 1
        thm = m.group(1)
        axs = {a.strip() for a in m.group(2).split(",") if a.strip()}
        extra = axs - ALLOWED_AXIOMS
        if extra:
            print(f"FAIL: {thm} uses disallowed axioms: {sorted(extra)}", file=sys.stderr)
            bad += 1
    if found == 0:
        print("FAIL: no '#print axioms' lines found in build log", file=sys.stderr)
        return 1
    if bad:
        return 1
    print(f"Axiom scan PASS: {found} theorem roots audited, standard axioms only")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-log", type=Path, default=None)
    args = ap.parse_args()

    if check_sources() != 0:
        return 1

    if args.build_log is not None:
        log_text = args.build_log.read_text(encoding="utf-8")
    else:
        proc = subprocess.run(
            ["lake", "build", "BautinLean.Axioms"],
            cwd=HERE,
            text=True,
            capture_output=True,
        )
        log_text = (proc.stdout or "") + "\n" + (proc.stderr or "")
        if proc.returncode != 0:
            # Force rebuild of Axioms if cached output didn't emit #print axioms
            print(log_text, file=sys.stderr)
            return proc.returncode
        if "depends on axioms:" not in log_text and "does not depend on any axioms" not in log_text:
            proc2 = subprocess.run(
                ["lake", "env", "lean", str(PKG / "Axioms.lean")],
                cwd=HERE,
                text=True,
                capture_output=True,
            )
            log_text = (proc2.stdout or "") + "\n" + (proc2.stderr or "")
            if proc2.returncode != 0:
                print(log_text, file=sys.stderr)
                return proc2.returncode

    return check_axioms(log_text)


if __name__ == "__main__":
    raise SystemExit(main())
