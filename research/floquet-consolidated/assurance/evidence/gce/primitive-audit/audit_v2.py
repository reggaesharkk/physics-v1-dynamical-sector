#!/usr/bin/env python3
"""Check the pinned Floquet export, allowing only certified proof irrelevance."""
import argparse
import json
import sys
from pathlib import Path
import audit
from proof_support import PRIVATE, shell

P = Path(__file__).resolve().parent
SHELLS = "30931b04ddf3aa4dfc7e557239105adcdad3730f631313c8aa41b7f093ebd23c"
CHECKPOINT = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
ROOT = "FloquetConcreteLedger.verified_floquet_return"
CHECKER = "c240b74c152a6b5f5a3abc51045d325effff746b6db40d2fe46b84a10bd63610"
AX = ["Classical.choice", "Quot.sound", "propext"]

def proof_rows():
    audit.require(audit.sha_file(P / "proof-shells.json") == SHELLS, "proof shells hash")
    cert = json.loads((P / "proof-shells.json").read_bytes())
    audit.require(cert["lean"] == audit.LEAN and cert["reference_sha256"] == audit.REFERENCE
                  and cert["catalog_sha256"] == audit.CATALOG, "proof shell identity")
    audit.require(audit.sha_file(P / "ProofRelevance.lean") == cert["lean_source_sha256"]
                  and audit.sha_file(P / "proof-relevance.log") == cert["lean_log_sha256"],
                  "Lean classification evidence")
    rows = {tuple(r["name"]): r for r in cert["rows"]}
    audit.require(len(rows) == len(cert["rows"]) and set(rows) == set(PRIVATE), "proof names")
    return rows

def receipt(home):
    base = home / "full-7bb6f13"
    rp = base / "ACCEPT.json"
    r = json.loads(rp.read_bytes())
    audit.require(r["status"] == "ACCEPT" and r["identity"]["root"] == ROOT
                  and r["identity"]["checkpoint"] == CHECKPOINT
                  and r["identity"]["lean"] == audit.LEAN
                  and r["identity"]["checker"] == CHECKER
                  and r["nanoda"]["exit"] == 0, "acceptance identity")
    audit.require(r["stream"]["sha256"] == audit.STREAM and r["stream"]["bytes"] == 3662651274
                  and r["stream"]["declarations"] == 1001529 and r["stream"]["axioms"] == AX,
                  "acceptance stream")
    pol = r["policy"]
    audit.require(pol["permitted_axioms"] == AX and pol["unpermitted_axiom_hard_error"]
                  and not pol["unsafe_permit_all_axioms"] and pol["nat_extension"]
                  and pol["string_extension"], "acceptance policy")
    matches = []
    for d in base.iterdir():
        if d.name.isdigit() and d.is_dir() and not d.is_symlink():
            log, cfg = d / "nanoda.log", d / "strict.json"
            if log.is_file() and cfg.is_file() and audit.sha_file(log) == r["nanoda"]["log_sha256"]:
                if json.loads(cfg.read_bytes()) == pol and "no typechecker errors" in log.read_text(encoding="utf-8"):
                    matches.append(d.name)
    audit.require(bool(matches), "matching successful Nanoda log and configuration missing")
    return {"receipt_sha256": audit.sha_file(rp), "nanoda_log_sha256": r["nanoda"]["log_sha256"],
            "nanoda_run": sorted(matches)}

def compare(scan, catalog, proofs):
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
        if n in proofs:
            try:
                actual_shell = shell(scan, n)
                ref = proofs[n]
                if (actual_shell["shell_sha256"] == ref["shell_sha256"]
                        and actual_shell["type_sha256"] == ref["type_sha256"]):
                    used.append({"name": audit.shown(n), "reference_value_sha256": ref["value_sha256"],
                                 "export_value_sha256": actual_shell["value_sha256"]})
                    continue
                bad.append({"name": audit.shown(n), "reference": ref, "actual": actual_shell})
            except ValueError as e:
                bad.append({"name": audit.shown(n), "error": str(e)})
        else:
            bad.append({"name": audit.shown(n), "reference_sha256": rows[n][0], "actual_sha256": actual})
    scan.unchanged()
    return {"checked_declarations": len(required), "primitive_roots_present": sorted(map(audit.shown, present)),
            "proof_irrelevance_used": used, "unresolved": bad}

def run(raw, home):
    import verify_package
    verify_package.main()
    audit.require(audit.sha_file(P / "catalog.json") == audit.CATALOG, "catalog hash")
    catalog = json.loads((P / "catalog.json").read_bytes())
    proofs = proof_rows()
    receipt_info = receipt(home)
    scan = audit.Scan(raw, set(tuple(r["name"]) for r in catalog["rows"]), progress=True)
    audit.require(scan.hash == audit.STREAM and raw.stat().st_size == 3662651274, "stream hash or size")
    audit.require(scan.root_found == 1 and scan.count == 1001529, "theorem or declaration count")
    audit.require(scan.axioms == {("Classical","choice"),("Quot","sound"),("propext",)}, "axioms")
    result = compare(scan, catalog, proofs)
    result.update({"status": "INCOMPLETE" if result["unresolved"] else "MATCH",
                   "comparison": "certified-proof-irrelevance-v2",
                   "stream_sha256": scan.hash, "catalog_sha256": audit.CATALOG,
                   "proof_shells_sha256": SHELLS, "lean": audit.LEAN,
                   "audit_v2_sha256": audit.sha_file(Path(__file__)),
                   "package_manifest_sha256": audit.sha_file(P / "manifest.json"), **receipt_info})
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--home", type=Path, default=Path.home())
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    audit.require(not a.report.exists(), "report already exists")
    try:
        result = run(a.home / "full-7bb6f13/final.ndjson", a.home)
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

