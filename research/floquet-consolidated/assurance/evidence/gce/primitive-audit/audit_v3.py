#!/usr/bin/env python3
"""Compare the exact export against the pinned primitive reference."""
import argparse
import json
import sys
from pathlib import Path
import audit
import audit_v2
from proof_support import PRIVATE, shell

P = Path(__file__).resolve().parent
BINDERS = "3ac9b03ebc4bca5f00d883c30ac7cb62b432700b1f7d7d69a094347564f1631f"
RECEIPT = "469ffc2029a3942ba47afd747f6a531f8a180feef3d590c4b2c8cf3465031b26"
NANODA_LOG = "c7f05778a787e77dc397fa211854638fb0403cf97ce24af252eee4f9c0ba314d"

def binder_rows():
    proofs = audit_v2.proof_rows()
    audit.require(audit.sha_file(P / "binder-shells.json") == BINDERS, "binder shells hash")
    data = json.loads((P / "binder-shells.json").read_bytes())
    audit.require(data["lean"] == audit.LEAN and data["reference_sha256"] == audit.REFERENCE
                  and data["proof_shells_sha256"] == audit_v2.SHELLS, "binder identity")
    rows = {tuple(r["name"]): r for r in data["rows"]}
    audit.require(len(rows) == len(data["rows"]) and set(rows) == set(PRIVATE), "binder names")
    for n in rows:
        audit.require(all(rows[n]["reference"][k] == proofs[n][k] for k in proofs[n]
                          if k != "name"), "proof classification mismatch")
    return rows

def classify(scan, n, entry):
    actual = shell(scan, n)
    for label in ("reference", "two_outer_implicit"):
        expected = entry[label]
        if (actual["shell_sha256"] == expected["shell_sha256"]
                and actual["type_sha256"] == expected["type_sha256"]):
            return label, actual
    return None, actual

def compare(scan, catalog, binders):
    rows = {tuple(r["name"]): (r["hash"], set(map(tuple, r["deps"]))) for r in catalog["rows"]}
    audit.require(len(rows) == len(catalog["rows"]), "duplicate catalog name")
    present = set(scan.names) & set(audit.ROOTS)
    todo = list(present)
    if "nat" in scan.literals: todo += [("Nat",), ("Nat","zero"), ("Nat","succ")]
    if "str" in scan.literals:
        todo += [tuple(n.split(".")) for n in
                 "String String.ofList Char Char.ofNat List List.nil List.cons".split()]
    required = set()
    while todo:
        n = todo.pop()
        if n in required: continue
        audit.require(n in rows, "missing catalog dependency " + audit.shown(n))
        required.add(n); todo.extend(rows[n][1] - required)
    audit.require(("Nat",) in present, "no Nat")
    missing = required - set(scan.records)
    audit.require(not missing, "missing declarations " + ", ".join(sorted(map(audit.shown, missing))[:20]))
    used, bad = [], []
    for n in sorted(required, key=audit.shown):
        actual = scan.declaration(n)[0]
        if actual == rows[n][0]: continue
        if n in binders:
            try:
                label, actual_shell = classify(scan, n, binders[n])
                if label is not None:
                    used.append({"name": audit.shown(n), "variant": label,
                                 "reference_value_sha256": binders[n]["reference"]["value_sha256"],
                                 "export_value_sha256": actual_shell["value_sha256"]})
                    continue
                bad.append({"name": audit.shown(n), "actual": actual_shell,
                            "expected": binders[n]})
            except ValueError as e:
                bad.append({"name": audit.shown(n), "error": str(e)})
        else:
            bad.append({"name": audit.shown(n), "reference_sha256": rows[n][0], "actual_sha256": actual})
    scan.unchanged()
    return {"checked_declarations": len(required), "primitive_roots_present": sorted(map(audit.shown, present)),
            "proof_irrelevance_used": used, "unresolved": bad}

def run(home):
    import verify_package
    verify_package.main()
    audit.require(audit.sha_file(P / "catalog.json") == audit.CATALOG, "catalog hash")
    catalog = json.loads((P / "catalog.json").read_bytes())
    binders = binder_rows()
    info = audit_v2.receipt(home)
    audit.require(info["receipt_sha256"] == RECEIPT and info["nanoda_log_sha256"] == NANODA_LOG,
                  "pinned acceptance evidence mismatch")
    receipt = json.loads((home / "full-7bb6f13/ACCEPT.json").read_bytes())
    identity = receipt["identity"]
    audit.require(identity["mathlib"] == "56a005855ea17e0b0958f73ec801ae140b0a1679"
                  and identity["driver"] == "a62dd5da02f811e47310f2d7af4fa8c653e1f04595700a19abdfb62a55983094"
                  and identity["exporter"] == "51fbcd9a90f152d4a166984fe03416a007ba0e69ecd45352dbd1cc269225e5d2",
                  "tool identity")
    raw = home / "full-7bb6f13/final.ndjson"
    scan = audit.Scan(raw, set(tuple(r["name"]) for r in catalog["rows"]), progress=True)
    audit.require(scan.hash == audit.STREAM and raw.stat().st_size == 3662651274, "stream hash or size")
    audit.require(scan.root_found == 1 and scan.count == 1001529, "theorem or declaration count")
    audit.require(scan.axioms == {("Classical","choice"),("Quot","sound"),("propext",)}, "axioms")
    result = compare(scan, catalog, binders)
    result.update({"status": "INCOMPLETE" if result["unresolved"] else "MATCH",
                   "comparison": "certified-binder-proof-irrelevance-v3",
                   "stream_sha256": scan.hash, "catalog_sha256": audit.CATALOG,
                   "proof_shells_sha256": audit_v2.SHELLS, "binder_shells_sha256": BINDERS,
                   "lean": audit.LEAN, "audit_v3_sha256": audit.sha_file(Path(__file__)),
                   "package_manifest_sha256": audit.sha_file(P / "manifest.json"), **info})
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--home", type=Path, default=Path.home())
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    audit.require(not a.report.exists(), "report already exists")
    try:
        result = run(a.home)
    except (ValueError, KeyError, IndexError, OSError, TypeError) as e:
        result = {"status": "INCOMPLETE", "error": str(e)}
    with a.report.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, sort_keys=True); f.write("\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "MATCH" else 1

if __name__ == "__main__":
    try: sys.exit(main())
    except (ValueError, OSError) as e:
        print("INCOMPLETE:", e, file=sys.stderr); sys.exit(1)
