#!/usr/bin/env python3
"""Reproduce the two narrowly allowed binder variants from the pinned reference."""
from pathlib import Path
import audit
import audit_v2
from proof_support import PRIVATE, shell
from binder_support import variant_shell

P = Path(__file__).resolve().parent

def main():
    proofs = audit_v2.proof_rows()
    audit.require(audit.sha_file(P / "reference.ndjson") == audit.REFERENCE, "reference hash")
    s = audit.Scan(P / "reference.ndjson", None)
    rows = []
    for n in PRIVATE:
        ref = shell(s, n)
        audit.require(all(ref[k] == proofs[n][k] for k in ref), "reference proof shell")
        alt = variant_shell(s, n)
        rows.append({"name": n, "reference": ref, "two_outer_implicit": alt})
    s.unchanged()
    data = {"lean": audit.LEAN, "reference_sha256": audit.REFERENCE,
            "proof_shells_sha256": audit_v2.SHELLS,
            "change": "first two forallE binderInfo fields from default to implicit",
            "rows": rows}
    out = P / "binder-shells.json"
    with out.open("xb") as f:
        f.write(audit.encode(data) + b"\n")
    print("Binder shells SHA-256", audit.sha_file(out))

if __name__ == "__main__": main()
