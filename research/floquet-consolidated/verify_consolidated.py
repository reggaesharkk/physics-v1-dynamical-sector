"""Verify archived evidence and bindings. This does not execute Lean or Nanoda."""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from functools import lru_cache
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FORMAL = REPO / "research/floquet-formal-v47"
HEAD = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
ROOT = "FloquetConcreteLedger.verified_floquet_return"
INDEX_SHA = "c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf"
POLICY_SHA = "c43941ac2fab01595feeef74ac44343c5fbec6a54bdb57bacbf0f26fec904f5e"
STREAM_SHA = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
ALLOWED = {"Classical.choice", "Quot.sound", "propext"}


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


@lru_cache(maxsize=None)
def hashfile(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def path_from_repo(s):
    q = PurePosixPath(s)
    need(s and not q.is_absolute() and ".." not in q.parts and "\\" not in s
         and ":" not in s and q.as_posix() == s, "unsafe path " + s)
    p = REPO.joinpath(*q.parts)
    need(p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(REPO.resolve()), "missing path " + s)
    return p


def read_json(p):
    return json.loads(p.read_bytes())


def signed(raw, key):
    doc = json.loads(raw)
    need(set(doc) == {"payload", "signature"}, "receipt shape")
    key.verify(base64.b64decode(doc["signature"], validate=True), canon(doc["payload"]))
    return doc["payload"]


def permitted(a):
    need(set(a) <= ALLOWED, "unexpected axiom")


def validate_names(names, expected):
    need(len(names) == len(set(names)) and set(names) == set(expected), "node coverage")


def check_manifest():
    manifest = {}
    for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h, n = line.split("  ", 1)
        q = PurePosixPath(n)
        need(len(h) == 64 and all(c in "0123456789abcdef" for c in h)
             and not q.is_absolute() and ".." not in q.parts and "\\" not in n
             and q.as_posix() == n and n not in manifest, "manifest entry")
        manifest[n] = h
    files = {}
    for p in HERE.rglob("*"):
        need(not p.is_symlink(), "symlink in package")
        if p.is_file() and p != HERE / "SHA256SUMS":
            files[p.relative_to(HERE).as_posix()] = p
    need(set(files) == set(manifest), "manifest coverage")
    for n, p in files.items():
        need(hashfile(p) == manifest[n], "manifest hash " + n)
    print("Manifest:", len(files), "files", flush=True)


def check_rows(idx, key):
    template = (FORMAL / "root_statement.txt").read_text(encoding="utf-8").strip()
    pattern = re.escape(template).replace(re.escape("{L}"), r"(?P<L>[0-9]+)", 1)
    pattern = re.compile(pattern.replace(re.escape("{L}"), r"(?P=L)"))
    file_hashes = {n: hashfile(FORMAL / n) for n in
                   ("FloquetCore.lean", "campaign.py", "generate.py", "lean_chunk.py",
                    "policy.json", "root_statement.txt", "shared.py")}
    rows = {}
    need(set(idx["rows"]) == {str(i) for i in range(2400)}, "row index coverage")
    for i in range(2400):
        d = FORMAL / "evidence/rows" / f"{i:04d}"
        raw = (d / "receipt.json").read_bytes()
        p = signed(raw, key); b = p["binding"]
        source = (d / f"Row{i:04d}.lean").read_bytes()
        log = (d / "lean.log").read_bytes()
        need(p["status"] == "accepted" and p["exit_code"] == 0 and set(p["axioms"]) == ALLOWED
             and b["index"] == i and b["files_sha256"] == file_hashes
             and b["toolchain"]["git"] == "eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
             and sha(source) == b["source_sha256"] and sha(log) == p["log_sha256"], "row binding " + str(i))
        m = re.search(r"(?ms)^theorem pilot_" + str(i) + r"_pass :\s*(.*?)\s*:=\s*\n",
                      source.decode().replace("\r\n", "\n"))
        need(m and pattern.fullmatch(m[1].strip()) and sha(m[1].strip().encode()) == b["statement_sha256"],
             "row statement " + str(i))
        row = dict(receipt_sha256=sha(raw), source_sha256=b["source_sha256"],
                   statement_sha256=b["statement_sha256"], input_row_sha256=b["input_row_sha256"])
        need(row == idx["rows"][str(i)], "row index " + str(i))
        rows[i] = row
    print("Signed rows:", len(rows), flush=True)
    return rows


def check_nodes(idx, rows, key):
    files = read_json(HERE / "nodes-index.json")
    expected = [n["module"] for n in idx["nodes"]]
    validate_names(list(files), expected)
    need(len(expected) == 898, "node count")
    nodes, receipts, source_paths, artifacts = {}, {}, {}, {}
    for n in idx["nodes"]:
        name = n["module"]; f = files[name]
        need(f["directory"] == n["directory"], "node directory " + name)
        src = path_from_repo(f["source_path"])
        rp = path_from_repo(f["receipt_path"]); lp = path_from_repo(f["log_path"])
        raw = rp.read_bytes(); p = signed(raw, key); b, result = p["binding"], p["result"]
        need(b["module"] == name and result["status"] == "accepted" and result["exit_code"] == 0
             and result.get("roots", {}) == n["roots"] and hashfile(src) == n["source_sha256"] == b["source_sha256"]
             and sha(raw) == n["receipt_sha256"] and hashfile(lp) == result["log_sha256"],
             "node binding " + name)
        for a in result.get("roots", {}).values():
            permitted(a)
        for fn, h in result.get("artifacts", {}).items():
            k = n["directory"] + "/" + fn
            need(idx["artifact_hashes"].get(k) == h, "compiled index " + k)
            artifacts[k] = h
        need(result["artifacts"][name + ".olean"] == result["olean_sha256"], "olean " + name)
        nodes[name], receipts[name], source_paths[name] = n, p, src
    need(artifacts == idx["artifact_hashes"] and len(artifacts) == 4490, "compiled index coverage")
    def triple(name):
        return (name, nodes[name]["receipt_sha256"], receipts[name]["result"]["olean_sha256"])
    def bind(name, deps):
        need(sha(canon([triple(k) for k in deps])) == receipts[name]["binding"]["dependencies_sha256"],
             "dependency digest " + name)
    core_set = {k for k,n in nodes.items() if n["directory"].startswith("port-prod36/")
                or receipts[k]["binding"].get("kind") == "core"}
    done, active, core = set(), set(), []
    def visit(k):
        if k in done or k not in core_set:
            return
        need(k not in active, "core import cycle")
        active.add(k)
        for line in re.findall(r"^(?:public )?import\s+([^\r\n]+)", source_paths[k].read_text(encoding="utf-8"), re.M):
            for dep in line.split():
                visit(dep)
        active.remove(k); done.add(k); core.append(k)
    for k in ("PointCenters", "AffineInteger", "CanonicalWallFlow", "WallVariationExistence",
              "WallTubeExistence", "StepBinding", "InflatedInteger", "ShardedSimplicity"):
        visit(k)
    need(len(core) == len(core_set) == 94, "core coverage")
    for i,k in enumerate(core):
        b = receipts[k]["binding"]
        if "prior_sha256" in b:
            d = [(q,receipts[q]["result"]["olean_sha256"]) for q in core[:i]]
            need(sha(canon(d)) == b["prior_sha256"], "legacy dependency " + k)
        else:
            bind(k, core[:i])
    centers = [f"CenterBlock{i*50:04d}" for i in range(48)]
    shards = [idx["shards"][str(i)] for i in range(48)]
    groups = [idx["groups"][str(i)] for i in range(12)]
    chunks = sorted((k for k in nodes if re.fullmatch(r"(?:Chunk|WideChunk|Single)\d{4}", k)),
                    key=lambda k: int(k[-4:]))
    narrow = [k for k in chunks if k.startswith("Chunk")]
    wide = [k for k in chunks if not k.startswith("Chunk")]
    for k in centers:
        bind(k, core)
    bind("ConcreteLedger28", core + centers)
    seen = set()
    for k in chunks:
        b = receipts[k]["binding"]; inp = b["inputs"]
        need(b["kind"] == "chunk", "chunk kind")
        bind(k, core + [centers[int(k[-4:]) // 50]])
        for q in (inp if isinstance(inp,list) else inp["rows"]):
            i = q["index"]
            need(i in rows and i not in seen and all(q.get(a) == v for a,v in rows[i].items()),
                 "chunk row " + str(i))
            seen.add(i)
    need(seen == set(range(2400)), "chunk coverage")
    for i,k in enumerate(shards):
        b=receipts[k]["binding"]
        need(b["kind"] == "shard" and b["inputs"]["block"] == i, "shard scope")
        sub=[c for c in chunks if int(c[-4:]) // 50 == i]
        bind(k, core + [centers[i]] + sub)
    ports=["SignedReturnJoint72","ReturnFloquet72","ReturnInterior72","ReturnLedger72"]
    deps=core + [k for k in ("SectionSimplicity","ConcreteLedger28") if k not in core]
    for k in ports:
        if k=="ReturnLedger72":
            deps += centers
        bind(k,deps); deps=deps+[k]
    for i,k in enumerate(groups):
        b=receipts[k]["binding"]
        need(b["scope"] == {"group":i,"blocks":list(range(4*i,4*i+4))}, "group scope")
        bind(k,["ConcreteLedger28"]+shards[4*i:4*i+4])
    final=core+centers+["ConcreteLedger28"]+ports+shards+narrow+wide+groups
    validate_names(final,set(nodes)-{"VerifiedReturn57"})
    need(len(final)==897, "final dependency count")
    bind("VerifiedReturn57",final)
    need(set(receipts["VerifiedReturn57"]["result"]["roots"]) == {ROOT}
         and set(receipts["VerifiedReturn57"]["result"]["roots"][ROOT]) == ALLOWED, "root axioms")
    print("Signed nodes:", len(nodes), "dependencies:",len(final),"shards:",len(shards),"groups:",len(groups),flush=True)


def check_remote_additions():
    m=read_json(HERE/"remote-v47-additions.json")
    need(m["source_commit"]=="9741c43240c5b37564cc7fc8c9f39f25b3ad6d6c"
         and m["checkpoint"]==HEAD and len(m["files"])==370, "remote V47 identity")
    tree={}
    raw=subprocess.check_output(["git","-C",str(REPO),"ls-tree","-r","-z",m["source_commit"]])
    for e in raw.split(b"\0"):
        if not e:continue
        meta,path=e.split(b"\t",1);mode,kind,oid=meta.decode().split()
        if kind=="blob":tree[path.decode()]=oid
    for n,item in m["files"].items():
        p=path_from_repo(n)
        need(tree.get(n)==item["git_blob"] and hashfile(p)==item["sha256"]
             and p.stat().st_size==item["bytes"],"remote V47 blob "+n)
    for line in (FORMAL/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        h,n=line.split("  ",1)
        q=PurePosixPath(n)
        need(not q.is_absolute() and ".." not in q.parts and "\\" not in n
             and hashfile(FORMAL.joinpath(*q.parts))==h,"V47 manifest "+n)
    print("Remote V47 additions:",len(m["files"]),"and corrected V47 manifest",flush=True)


def check_gce():
    a=HERE/"assurance"
    subprocess.run([sys.executable,"-B",str(a/"finalize.py"),"--verify"],check=True)
    v=read_json(a/"verdict.json")
    receipt=read_json(a/"evidence/gce/full-7bb6f13/ACCEPT.json")
    g=read_json(a/"evidence/gce-observations.json")
    prim=read_json(a/"evidence/gce/primitive-audit/result.json")
    need(v["status"] == receipt["status"] == g["strict_nanoda"] == "ACCEPT"
         and receipt["identity"]["checkpoint"] == HEAD and receipt["identity"]["root"] == ROOT
         and receipt["nanoda"]["exit"] == receipt["export"]["exit"] == 0
         and receipt["stream"]["sha256"] == STREAM_SHA and receipt["stream"]["declarations"] == 1001529
         and set(receipt["policy"]["permitted_axioms"]) == set(receipt["stream"]["axioms"]) == ALLOWED
         and receipt["policy"]["unpermitted_axiom_hard_error"] is True
         and receipt["policy"]["unsafe_permit_all_axioms"] is False
         and prim["status"] == "MATCH" and prim["unresolved"] == [] and prim["stream_sha256"] == STREAM_SHA,
         "GCE acceptance evidence")
    print("Recorded strict Nanoda ACCEPT and primitive MATCH",flush=True)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--expect-head")
    a=ap.parse_args()
    actual=subprocess.check_output(["git","-C",str(REPO),"rev-parse","HEAD"],text=True).strip()
    if a.expect_head:
        need(actual == a.expect_head, "checkout is not the requested exact head")
    subprocess.run(["git","-C",str(REPO),"merge-base","--is-ancestor",HEAD,actual],check=True)
    check_manifest()
    idxfile=HERE/"assurance/evidence/preserved/evidence-index.json"
    need(hashfile(idxfile)==INDEX_SHA and hashfile(FORMAL/"policy.json")==POLICY_SHA, "pinned index or policy")
    idx=read_json(idxfile)
    need(idx["checkpoint"]==HEAD, "checkpoint")
    key=Ed25519PublicKey.from_public_bytes(base64.b64decode(read_json(FORMAL/"policy.json")["public_key"],validate=True))
    rows=check_rows(idx,key)
    check_nodes(idx,rows,key)
    check_remote_additions()
    check_gce()
    print("FLOQUET_EVIDENCE_ACCEPT",actual,flush=True)


if __name__=="__main__":
    main()
