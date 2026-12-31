#!/usr/bin/env python3
"""Check extracted package files against the package manifest."""
import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent

def main():
    manifest = json.loads((P / "manifest.json").read_text(encoding="utf-8"))
    expected = set(manifest) | {"manifest.json"}
    actual = {p.name for p in P.iterdir()}
    if actual != expected:
        raise ValueError("unexpected or missing files: " + str(sorted(actual ^ expected)))
    for n, entry in manifest.items():
        if Path(n).name != n or "/" in n or "\\" in n:
            raise ValueError("invalid name")
        p = P / n
        if not p.is_file() or p.is_symlink(): raise ValueError("not a regular file: " + n)
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != entry["sha256"] or p.stat().st_size != entry["bytes"]:
            raise ValueError("hash mismatch: " + n)
    print("Package manifest verified:", len(manifest), "files")

if __name__ == "__main__": main()

