"""Finalize or verify the local assurance package. No proof execution."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
SUMS = ROOT / "SHA256SUMS"
HEAD = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
THEOREM = "FloquetConcreteLedger.verified_floquet_return"
ALLOWED = ["Classical.choice", "Quot.sound", "propext"]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def package_files():
    result = {}
    for path in ROOT.rglob("*"):
        need(not path.is_symlink(), "symbolic link: " + str(path))
        if path.is_file() and path != SUMS:
            name = path.relative_to(ROOT).as_posix()
            need("\n" not in name and "\r" not in name, "invalid filename")
            result[name] = path
    return dict(sorted(result.items()))


def build_verdict():
    p = read("evidence/preserved-observations.json")
    g = read("evidence/gce-observations.json")
    s = read("evidence/source-correspondence.json")
    t = read("evidence/export-type-shape.json")
    r = read("evidence/runner-history-binding.json")
    b = read("evidence/gce-stream-binding.json")
    need(p["checkpoint"] == g["checkpoint"] == r["checkpoint"] == HEAD, "checkpoint")
    need((p["signed_rows"], p["shards"], p["groups"], p["signed_nodes"],
          p["final_dependency_count"]) == (2400, 48, 12, 898, 897), "coverage")
    need(p["final_kernel"]["status"] == "accepted" and p["final_kernel"]["exit_code"] == 0
         and p["final_kernel"]["roots"][THEOREM] == ALLOWED, "Lean root")
    need(g["status"] == g["strict_nanoda"] == "ACCEPT" and g["allowed_axioms"] == ALLOWED
         and g["primitive_status"] == "MATCH" and g["primitive_declarations"] == 513,
         "strict checker and primitives")
    need(b["exact_theorem_records"] == 1 and t["result"] == "MATCH"
         and b["stream"]["sha256"] == t["stream_sha256"] == g["stream_sha256"],
         "export identity")
    need(s["VerifiedReturn57"]["generated_source_matches"]
         and s["VerifiedReturn57"]["conclusion_definition_matches"]
         and len(p["ports"]) == 4 and not r["unmatched"], "source and historical binding")
    names = [
        "FINAL_ACCEPTANCE.md",
        "evidence/preserved-observations.json",
        "evidence/gce-observations.json",
        "evidence/gce-stream-binding.json",
        "evidence/export-type-shape.json",
        "evidence/source-correspondence.json",
        "evidence/scope-source-index.json",
        "evidence/dependency-bindings.json",
        "evidence/runner-history-binding.json",
        "evidence/gce/full-7bb6f13/ACCEPT.json",
        "evidence/gce/primitive-audit/nanoda-source-audit.json",
        "evidence/gce/primitive-audit/proof-relevance.log",
        "evidence/preserved/historical/audit-lean.log",
    ]
    return {
        "schema_version": 1,
        "status": "ACCEPT",
        "checkpoint": HEAD,
        "theorem": THEOREM,
        "statement": "FloquetReturnData.sectionPeriodicReturnSimpleConclusion ((2400 : ℝ) * FloquetBridge.nominalTime)",
        "verdict_scope": "Evidence-supported acceptance of the exact formal theorem, conditional on pinned tools and authentic historical execution records.",
        "kernel_execution": "Reused recorded successful Lean and strict Nanoda runs. No kernels were rerun.",
        "obligations": {
            "checkpoint_and_archive_integrity": "ACCEPT",
            "source_and_analytical_port_binding": "ACCEPT",
            "signed_rows_shards_groups": "ACCEPT",
            "dependency_binding": "ACCEPT",
            "export_root_and_type_spine": "ACCEPT",
            "declaration_coverage": "ACCEPT",
            "primitive_consistency": "ACCEPT",
            "strict_nanoda": "ACCEPT",
            "reproducible_source_to_binary_provenance": "PARTIAL",
            "canonical_first_return_identification": "PARTIAL",
            "external_physical_model_identification": "PARTIAL",
            "global_stability_or_other_parameter_claims": "REJECT",
        },
        "coverage": {
            "signed_rows": 2400, "shards": 48, "groups": 12, "analytical_ports": 4,
            "signed_nodes": 898, "final_dependency_nodes": 897, "primitive_closure": 513,
            "checked_export_declarations": g["declarations"], "permitted_axioms": ALLOWED,
        },
        "unresolved_obligations_for_exact_formal_statement": [],
        "remaining_boundaries": [
            "Reproducible source-to-binary builds of the checker and exporter were not established.",
            "Historical execution authenticity and pinned tool soundness remain trust assumptions.",
            "Canonical first-return identification and external physical-model equivalence require additional work.",
            "Global stability, other parameter configurations and minimal return time are unproved by this statement.",
        ],
        "nanoda_pretty_printer_error": "Unable to print axioms",
        "evidence_sha256": {name: digest(ROOT / name) for name in names},
    }


def verify():
    lines = SUMS.read_text(encoding="utf-8").splitlines()
    entries = {}
    for line in lines:
        value, name = line.split("  ", 1)
        p = PurePosixPath(name)
        need(len(value) == 64 and all(c in "0123456789abcdef" for c in value)
             and not p.is_absolute() and ".." not in p.parts and "\\" not in name
             and p.as_posix() == name and name not in entries, "invalid manifest entry")
        entries[name] = value
    files = package_files()
    need(set(entries) == set(files), "missing or extra package files")
    for name, path in files.items():
        need(digest(path) == entries[name], "hash mismatch: " + name)
    need(read("verdict.json") == build_verdict(), "verdict evidence binding")
    print("Verified", len(files), "package files and verdict evidence bindings")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify()
        return
    verdict = build_verdict()
    (ROOT / "verdict.json").write_bytes(
        (json.dumps(verdict, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
    files = package_files()
    SUMS.write_bytes("".join(digest(p) + "  " + n + "\n" for n, p in files.items()).encode("utf-8"))
    print("Wrote verdict.json and SHA256SUMS for", len(files), "files")


if __name__ == "__main__":
    main()
