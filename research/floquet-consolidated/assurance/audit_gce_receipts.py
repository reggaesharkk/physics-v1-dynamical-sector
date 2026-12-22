import hashlib, json, re
from pathlib import Path
OUT = Path(__file__).resolve().parent
G = OUT / "evidence" / "gce"
A = G / "primitive-audit"
F = G / "full-7bb6f13"
RUN = F / "1797839955948934953"
P = OUT / "evidence" / "preserved"

HEAD = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
ROOT = "FloquetConcreteLedger.verified_floquet_return"
LEAN = "eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
MATH = "56a005855ea17e0b0958f73ec801ae140b0a1679"
STREAM = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
CHECKER = "c240b74c152a6b5f5a3abc51045d325effff746b6db40d2fe46b84a10bd63610"
EXPORTER = "51fbcd9a90f152d4a166984fe03416a007ba0e69ecd45352dbd1cc269225e5d2"
DRIVER = "a62dd5da02f811e47310f2d7af4fa8c653e1f04595700a19abdfb62a55983094"
INDEX = "c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf"
ALLOWED = ["Classical.choice", "Quot.sound", "propext"]
def need(v, msg):
    if not v: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def hashfile(f): return sha(f.read_bytes())
def read(f): return json.loads(f.read_bytes())

def main():
    stream_observed = read(OUT / "evidence" / "gce-stream-binding.json")
    manifest = read(G / "MANIFEST.json")
    need(stream_observed["archive_sha256"] == "96c215ad5d4e2141eaefd6c736bb3486df0c1c851a8238f88cb81314f62ef88a"
         and stream_observed["archive_bytes"] == 822740553
         and stream_observed["exact_theorem_records"] == 1
         and stream_observed["stream"] == manifest["full-7bb6f13/final.ndjson"], "stream observation")
    for name, info in manifest.items():
        if name == "full-7bb6f13/final.ndjson": continue
        f = G / name
        need(f.is_file() and f.stat().st_size == info["bytes"] and hashfile(f) == info["sha256"],
             "GCE manifest " + name)
    receipt = read(F / "ACCEPT.json")
    exported = read(F / "export.json")
    strict = read(RUN / "strict.json")
    final_status = read(RUN / "status.json")
    need(hashfile(F / "ACCEPT.json") == "469ffc2029a3942ba47afd747f6a531f8a180feef3d590c4b2c8cf3465031b26", "accept receipt")
    identity = receipt["identity"]
    need(identity == dict(checkpoint=HEAD, root=ROOT, lean=LEAN, mathlib=MATH,
                          checker=CHECKER, exporter=EXPORTER, driver=DRIVER), "identity")
    need(receipt["status"] == "ACCEPT" and receipt["export"]["exit"] == receipt["nanoda"]["exit"] == 0,
         "exit statuses")
    need(exported["identity"] == identity and exported["export"] == receipt["export"]
         and exported["stream"] == receipt["stream"], "export binding")
    need(final_status["identity"] == identity and final_status["stream"] == receipt["stream"]
         and final_status["nanoda"] == receipt["nanoda"], "run status binding")
    need(receipt["stream"] == dict(axioms=ALLOWED, bytes=3662651274, declarations=1001529, sha256=STREAM),
         "stream policy")
    need(strict == receipt["policy"] and strict == dict(use_stdin=True, num_threads=8,
        permitted_axioms=ALLOWED, unpermitted_axiom_hard_error=True,
        unsafe_permit_all_axioms=False, nat_extension=True, string_extension=True, print_success_message=True),
        "strict policy")
    need(hashfile(G / "Full57.py") == DRIVER and hashfile(P / "evidence-index.json") == INDEX, "driver/index binding")
    need(INDEX in (G / "Full57.py").read_text(encoding="utf-8")
         and "[exe,'VerifiedReturn57','--',ROOT]" in (G / "Full57.py").read_text(encoding="utf-8")
         and receipt["stream"]["sha256"] == stream_observed["stream"]["sha256"], "export invocation binding")
    need(hashfile(RUN / "nanoda.log") == receipt["nanoda"]["log_sha256"]
         == "c7f05778a787e77dc397fa211854638fb0403cf97ce24af252eee4f9c0ba314d", "Nanoda log")
    need(hashfile(RUN / "export.log") == receipt["export"]["log_sha256"], "export log")
    log = (RUN / "nanoda.log").read_text(encoding="utf-8")
    m = re.search(r"Checked (\d+) declarations with no typechecker errors", log)
    need(m and int(m[1]) == receipt["stream"]["declarations"], "Nanoda success count")

    pm = read(A / "manifest.json")
    for name, info in pm.items():
        f = A / name
        need(f.is_file() and f.stat().st_size == info["bytes"] and hashfile(f) == info["sha256"], "primitive manifest " + name)
    v = read(A / "result.json")
    pins = {"audit_v3_sha256":"audit_v3.py", "binder_shells_sha256":"binder-shells.json",
            "catalog_sha256":"catalog.json", "proof_shells_sha256":"proof-shells.json",
            "package_manifest_sha256":"manifest.json"}
    need(all(v[k] == hashfile(A / n) for k,n in pins.items()), "primitive pinned files")
    need(v["status"] == "MATCH" and v["unresolved"] == [] and v["checked_declarations"] == 513
         and v["stream_sha256"] == STREAM and v["receipt_sha256"] == hashfile(F / "ACCEPT.json")
         and v["nanoda_log_sha256"] == receipt["nanoda"]["log_sha256"] and v["lean"] == LEAN,
         "primitive result binding")
    root_text = (A / "audit.py").read_text(encoding="utf-8")
    rm = re.search(r'ROOTS\s*=.*?"""(.*?)"""', root_text, re.S)
    need(rm is not None, "primitive root list")
    root_names = set(rm[1].split())
    cached = set(read(A / "nanoda-source-audit.json")["cached_names"])
    present = set(v["primitive_roots_present"])
    need(cached <= root_names and present <= root_names, "primitive root coverage")
    need(root_names - present == {"Nat.lor", "Nat.xor", "String.mk"}, "primitive absent roots")
    catalog = read(A / "catalog.json")
    rows = {tuple(r["name"]): set(map(tuple,r["deps"])) for r in catalog["rows"]}
    need(len(rows) == len(catalog["rows"]), "duplicate primitive catalog")
    todo, closure = [tuple(n.split(".")) for n in v["primitive_roots_present"]], set()
    while todo:
        n = todo.pop()
        if n in closure: continue
        need(n in rows, "primitive dependency " + str(n))
        closure.add(n); todo.extend(rows[n] - closure)
    need(len(closure) == v["checked_declarations"], "primitive dependency closure")
    binder, proof = read(A / "binder-shells.json"), read(A / "proof-shells.json")
    need(binder["lean"] == proof["lean"] == LEAN
         and binder["reference_sha256"] == proof["reference_sha256"] == hashfile(A / "reference.ndjson")
         and binder["proof_shells_sha256"] == hashfile(A / "proof-shells.json")
         and proof["lean_log_sha256"] == hashfile(A / "proof-relevance.log")
         and proof["lean_source_sha256"] == hashfile(A / "ProofRelevance.lean"), "proof reference binding")
    br = {".".join(map(str,r["name"])):r for r in binder["rows"]}
    pr = {".".join(map(str,r["name"])):r for r in proof["rows"]}
    used = {r["name"]:r for r in v["proof_irrelevance_used"]}
    expected = {"_private.Init.Data.Nat.Basic.0.Nat.add_le_add_left.match_1_1",
                "_private.Init.Data.Nat.Basic.0.Nat.le.dest.match_1_1"}
    need(set(br) == set(pr) == set(used) == expected, "proof exceptions")
    plog = (A / "proof-relevance.log").read_text(encoding="utf-8")
    for n in expected:
        x, y, u = br[n], pr[n], used[n]
        need(n + " type_is_prop=true" in plog and u["variant"] == "two_outer_implicit"
             and all(x["reference"][k] == y[k] for k in ("shell_sha256","type_sha256","value_sha256"))
             and u["reference_value_sha256"] == x["reference"]["value_sha256"]
             and x["two_outer_implicit"]["value_sha256"] == x["reference"]["value_sha256"]
             and x["two_outer_implicit"]["type_sha256"] != x["reference"]["type_sha256"],
             "proof irrelevance certificate " + n)
    result = dict(status="ACCEPT", checkpoint=HEAD, root=ROOT, strict_nanoda="ACCEPT",
                  checker_version="0.4.19", checker_sha256=CHECKER, exporter_version="3.1.0",
                  exporter_sha256=EXPORTER, stream_sha256=STREAM, stream_bytes=3662651274,
                  declarations=1001529, allowed_axioms=ALLOWED, primitive_status="MATCH",
                  primitive_declarations=513, primitive_roots_not_in_export=sorted(root_names-present),
                  nanoda_cached_names_not_in_export=sorted(cached-present), proof_irrelevance_exceptions=sorted(expected),
                  nanoda_seconds=receipt["nanoda"]["seconds"], nanoda_peak_KiB=int(receipt["nanoda"]["peak_KiB"]),
                  export_seconds=receipt["export"]["seconds"], export_peak_KiB=int(receipt["export"]["peak_KiB"]),
                  nanoda_pretty_printer_warning="Unable to print axioms" in log,
                  source_binary_reproducible_build="NOT_ESTABLISHED", recorded_execution_reused=True)
    (OUT / "evidence" / "gce-observations.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("Strict receipt and primitive evidence bound", json.dumps(result), flush=True)
if __name__ == "__main__": main()
