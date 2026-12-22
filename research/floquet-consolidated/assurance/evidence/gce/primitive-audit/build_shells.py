#!/usr/bin/env python3
"""Rebuild the two proof-shell attestations with pinned local Lean."""
import json
import os
import subprocess
from pathlib import Path
import audit
from proof_support import PRIVATE, shell

P = Path(__file__).resolve().parent
T = Path.home() / ".elan/toolchains/leanprover--lean4---v4.35.0"
LEAN_EXE = "ec7a472d1c12a09b0c0c718f7427c2be527b3f5f07810fdbe076c2507c7a91ea"

def main():
    audit.require(os.name == "nt", "pinned Windows Lean required")
    audit.require(audit.sha_file(T / "bin/lean.exe") == LEAN_EXE, "Lean binary hash")
    audit.require(audit.sha_file(P / "reference.ndjson") == audit.REFERENCE, "reference hash")
    audit.require(audit.sha_file(P / "catalog.json") == audit.CATALOG, "catalog hash")
    env = {k:v for k,v in os.environ.items() if not k.startswith("LEAN_")}
    env["LEAN_SYSROOT"] = str(T)
    r = subprocess.run([str(T / "bin/lean.exe"), str(P / "ProofRelevance.lean")],
                       cwd=P, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (P / "proof-relevance.log").write_bytes(r.stdout)
    audit.require(r.returncode == 0, "Lean proposition check failed")
    log = r.stdout.decode("utf-8")
    for n in PRIVATE:
        audit.require(audit.shown(n) + " type_is_prop=true" in log,
                      "missing Lean proposition verdict " + audit.shown(n))
    audit.require(log.count("type_is_prop=true") == len(PRIVATE), "unexpected verdicts")
    scan = audit.Scan(P / "reference.ndjson", None)
    rows = [{"name": n, **shell(scan, n)} for n in PRIVATE]
    scan.unchanged()
    data = {"lean": audit.LEAN, "lean_exe_sha256": LEAN_EXE,
            "reference_sha256": audit.REFERENCE, "catalog_sha256": audit.CATALOG,
            "lean_source_sha256": audit.sha_file(P / "ProofRelevance.lean"),
            "lean_log_sha256": audit.sha_file(P / "proof-relevance.log"),
            "classification": "Lean.Meta.isProp on each declaration type",
            "rows": rows}
    (P / "proof-shells.json").write_bytes(audit.encode(data) + b"\n")
    print("Proof-shell SHA-256", audit.sha_file(P / "proof-shells.json"))
    print("Lean confirmed", len(PRIVATE), "proposition-valued definitions")

if __name__ == "__main__": main()

