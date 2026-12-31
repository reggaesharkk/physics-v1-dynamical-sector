#!/usr/bin/env python3
"""Reproduce only the small primitive reference with the pinned Windows toolchain."""
import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
import audit

P = Path(__file__).resolve().parent
T = Path.home() / ".elan/toolchains/leanprover--lean4---v4.35.0"
LEAN_EXE = "ec7a472d1c12a09b0c0c718f7427c2be527b3f5f07810fdbe076c2507c7a91ea"
EXPORT_EXE = "bda24bb3fafaf299ba472f944942d6293294b76559fafc9f166badd7c0f981b3"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    out = p.parse_args().out.resolve()
    audit.require(os.name == "nt", "This reference is pinned to the Windows executables")
    lean, export = T / "bin/lean.exe", T / "bin/leanexport.exe"
    audit.require(audit.sha_file(lean) == LEAN_EXE, "Lean executable hash")
    audit.require(audit.sha_file(export) == EXPORT_EXE, "exporter executable hash")
    audit.require(not out.exists(), "output already exists")
    env = {k:v for k,v in os.environ.items() if not k.startswith("LEAN_")}
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        env.update(LEAN_PATH=str(w), LEAN_SYSROOT=str(T))
        (w / "PrimitiveReference.lean").write_text("import Lean\n", encoding="utf-8")
        subprocess.run([str(lean), "-o", "PrimitiveReference.olean", "PrimitiveReference.lean"],
                       cwd=w, env=env, check=True)
        ref = w / "reference.ndjson"
        with ref.open("xb") as f:
            subprocess.run([str(export), "PrimitiveReference", "--",
                            *[".".join(map(str, n)) for n in audit.ROOTS]],
                           cwd=w, env=env, stdout=f, check=True)
        audit.require(audit.sha_file(ref) == audit.REFERENCE, "reference output differs")
        with ref.open("rb") as src, out.open("xb") as dst: shutil.copyfileobj(src, dst)
    print("Verified reference", audit.REFERENCE)

if __name__ == "__main__": main()

