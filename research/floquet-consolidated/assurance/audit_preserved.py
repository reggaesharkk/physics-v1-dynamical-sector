import base64, hashlib, json, re, subprocess, zipfile
from pathlib import Path, PurePosixPath
from collections import Counter
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OUT = Path(__file__).resolve().parent
P = Path(r"C:\Users\Asus\Documents\Codex\2026-12-16\physics-v1-5-colab-formal-verification\work\v47\preservation-7bb6f13")
W = P.parent / "closure67-worktree"
ZIP_SHA = "2295296aa8eb7fcef5f254eba73d3486ed82c733c23516765c4242405802c337"
HEAD = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
BASE = "13a039e54e4f9212be51fb728e23bde32a0bc20f"
LEAN = "eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
MATH = "56a005855ea17e0b0958f73ec801ae140b0a1679"
ROOT = "FloquetConcreteLedger.verified_floquet_return"
ALLOWED = {"Classical.choice", "Quot.sound", "propext"}
F = "work/repro-checkout-8bd/research/floquet-formal-v47/"
G = "assurance/git-checkpoint/"
GBASE = G + "research/floquet-local-closure67/"

def need(v, msg):
    if not v: raise ValueError(msg)

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(v): return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
def digest(v): return sha(canon(v))
def git(*args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(W), *args])

def safe(n):
    p = PurePosixPath(n)
    return bool(n) and not p.is_absolute() and ".." not in p.parts and "\\" not in n and ":" not in n and p.as_posix() == n

def axiom_log(raw):
    s = raw.decode("utf-8").replace("\r\n", "\n")
    out = {}
    for name, text in re.findall(r"^'([^']+)' depends on axioms: \[([^\]]*)\]", s, re.M):
        need(name not in out, "duplicate axiom log " + name)
        out[name] = {re.sub(r"\.\{[^}]*\}$", "", x.strip()) for x in text.split(",") if x.strip()}
    return out

def main():
    archive = P / "Floquet-closure-7bb6f13.zip"
    before = archive.stat()
    h = hashlib.sha256()
    nbytes = 0
    with archive.open("rb") as f:
        for block in iter(lambda: f.read(16 << 20), b""):
            h.update(block); nbytes += len(block)
            if nbytes % (2 << 30) == 0: print("Original archive hashed", nbytes, flush=True)
    after = archive.stat()
    need((before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns), "archive changed")
    need(nbytes == 7434587231 and h.hexdigest() == ZIP_SHA, "original archive identity")
    historical = json.loads((P / "pack-verdict.json").read_bytes())
    need(historical["status"] == "PASS" and historical["sha256"] == ZIP_SHA
         and historical["bytes"] == nbytes, "historical package verdict")
    need(git("cat-file", "-t", HEAD).strip() == b"commit", "checkpoint Git object")
    subprocess.run(["git", "--no-optional-locks", "-C", str(W), "merge-base", "--is-ancestor", BASE, HEAD], check=True)
    tree = {}
    for ent in git("ls-tree", "-r", "-z", HEAD, "--", "research/floquet-local-closure67",
                   "research/floquet-formal-v47").split(b"\0"):
        if ent:
            meta, path = ent.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            if mode == "100644" and kind == "blob": tree[path.decode()] = oid
    def git_blob(path, raw):
        oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        need(tree.get(path) == oid, "Git blob " + path)

    selected, dep_report = {}, {}
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        names = {i.filename for i in infos}
        need(len(names) == len(infos) and all(safe(n) for n in names), "ZIP names")
        need(all(not i.is_dir() and (i.external_attr >> 16) & 0o170000 != 0o120000 for i in infos), "ZIP file kinds")
        manifest = {}
        for line in z.read("SHA256SUMS").decode().splitlines():
            m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
            need(m and safe(m[2]) and m[2] not in manifest, "ZIP manifest line")
            manifest[m[2]] = m[1]
        need(names == set(manifest) | {"SHA256SUMS"}, "ZIP manifest coverage")
        def read(n):
            raw = z.read(n)
            need(sha(raw) == manifest[n], "ZIP member hash " + n)
            return raw
        idx_raw = read("assurance/evidence-index.json")
        idx = json.loads(idx_raw)
        need((idx["checkpoint"], idx["baseline"], idx["lean_git"], idx["mathlib"]) ==
             (HEAD, BASE, LEAN, MATH), "index identity")
        need(idx_raw == (P / "evidence-index.json").read_bytes(), "local index differs from archive")
        policy_raw = read(F + "policy.json")
        git_blob("research/floquet-formal-v47/policy.json", policy_raw)
        policy = json.loads(policy_raw)
        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy["public_key"], validate=True))
        def signed(path):
            raw = read(path); doc = json.loads(raw)
            need(set(doc) == {"payload", "signature"}, "receipt shape " + path)
            key.verify(base64.b64decode(doc["signature"], validate=True), canon(doc["payload"]))
            return doc["payload"]
        git_count = 0
        for path in sorted(n for n in names if n.startswith(G)):
            git_blob(path[len(G):], read(path)); git_count += 1
        files = {}
        for name in ("FloquetCore.lean", "campaign.py", "generate.py", "lean_chunk.py",
                     "policy.json", "root_statement.txt", "shared.py"):
            raw = read(F + name)
            git_blob("research/floquet-formal-v47/" + name, raw)
            files[name] = sha(raw)
        template = read(F + "root_statement.txt").decode().replace("\r\n", "\n").strip()
        template_rx = re.escape(template).replace(re.escape("{L}"), r"(?P<L>[0-9]+)", 1)
        template_rx = template_rx.replace(re.escape("{L}"), r"(?P=L)")
        template_rx = re.compile(template_rx)
        rows = {}
        for i in range(2400):
            d = F + f"evidence/rows/{i:04d}/"
            r = signed(d + "receipt.json"); b = r["binding"]
            need(r["status"] == "accepted" and r["exit_code"] == 0 and set(r["axioms"]) == ALLOWED
                 and b["index"] == i and b["files_sha256"] == files
                 and b["toolchain"]["git"] == LEAN
                 and b["checkpoint_sha256"] == "a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018",
                 "row binding " + str(i))
            src = read(d + f"Row{i:04d}.lean")
            log = read(d + "lean.log")
            need(sha(src) == b["source_sha256"] and sha(log) == r["log_sha256"], "row source/log " + str(i))
            s = src.decode().replace("\r\n", "\n")
            m = re.search(r"(?ms)^theorem pilot_" + str(i) + r"_pass :\s*(.*?)\s*:=\s*\n", s)
            need(m and template_rx.fullmatch(m[1].strip()) and sha(m[1].strip().encode()) == b["statement_sha256"],
                 "row statement " + str(i))
            need(axiom_log(log) == {f"FloquetV45.Row{i:04d}.pilot_{i}_pass": ALLOWED}, "row axiom log " + str(i))
            rows[i] = dict(receipt_sha256=manifest[d + "receipt.json"], source_sha256=b["source_sha256"],
                           statement_sha256=b["statement_sha256"], input_row_sha256=b["input_row_sha256"])
            need(rows[i] == idx["rows"][str(i)], "row index " + str(i))
            if i and i % 800 == 0: print("Signed rows checked", i, flush=True)
        N, R, all_artifacts = {}, {}, {}
        for n in idx["nodes"]:
            name = n["module"]; d = "work/" + n["directory"] + "/"
            need(name not in N, "duplicate module " + name)
            r = signed(d + "receipt.json"); b, v = r["binding"], r["result"]
            need(b["module"] == name and v["status"] == "accepted" and v["exit_code"] == 0
                 and n["roots"] == v.get("roots", {}) and all(set(a) <= ALLOWED for a in v.get("roots", {}).values()),
                 "node verdict " + name)
            need(manifest[d + "receipt.json"] == n["receipt_sha256"]
                 and sha(read(d + name + ".lean")) == b["source_sha256"] == n["source_sha256"]
                 and sha(read(d + "lean.log")) == v["log_sha256"], "node source/log " + name)
            for fn, hv in v.get("artifacts", {}).items():
                need(safe(fn) and "/" not in fn and manifest[d + fn] == hv
                     and idx["artifact_hashes"][n["directory"] + "/" + fn] == hv, "artifact binding " + name + "/" + fn)
                all_artifacts[n["directory"] + "/" + fn] = hv
            need(v["artifacts"][name + ".olean"] == v["olean_sha256"], "olean binding " + name)
            N[name], R[name] = n, r
        need(all_artifacts == idx["artifact_hashes"] and len(all_artifacts) == 4490, "compiled artifact index")
        need(len(N) == 898, "node count")

        def triple(name): return (name, N[name]["receipt_sha256"], R[name]["result"]["olean_sha256"])
        def dep_digest(names): return digest([triple(k) for k in names])
        def bind(name, names):
            b = R[name]["binding"]
            need(dep_digest(names) == b["dependencies_sha256"], "dependency digest " + name)
            dep_report[name] = dict(count=len(names), sha256=b["dependencies_sha256"], mode="receipt-and-olean triples")

        core_set = {k for k, n in N.items() if n["directory"].startswith("port-prod36/")
                    or R[k]["binding"].get("kind") == "core"}
        done, active, core = set(), set(), []
        def visit(k):
            if k in done or k not in core_set: return
            need(k not in active, "core import cycle " + k)
            active.add(k)
            source = read("work/" + N[k]["directory"] + "/" + k + ".lean").decode()
            for line in re.findall(r"^(?:public )?import\s+([^\r\n]+)", source, re.M):
                for dep in line.split(): visit(dep)
            active.remove(k); done.add(k); core.append(k)
        for k in ("PointCenters", "AffineInteger", "CanonicalWallFlow", "WallVariationExistence",
                  "WallTubeExistence", "StepBinding", "InflatedInteger", "ShardedSimplicity"): visit(k)
        need(len(core) == len(core_set) == 94, "core coverage")
        for i, k in enumerate(core):
            b = R[k]["binding"]
            if "prior_sha256" in b:
                hv = digest([(q, R[q]["result"]["olean_sha256"]) for q in core[:i]])
                need(hv == b["prior_sha256"], "legacy prior " + k)
                dep_report[k] = dict(count=i, sha256=hv, mode="legacy name-and-olean prefix")
            else: bind(k, core[:i])
        centers = [f"CenterBlock{i*50:04d}" for i in range(48)]
        shards = [idx["shards"][str(i)] for i in range(48)]
        groups = [idx["groups"][str(i)] for i in range(12)]
        chunks = sorted((k for k in N if re.fullmatch(r"(?:Chunk|WideChunk|Single)\d{4}", k)),
                        key=lambda k: int(k[-4:]))
        narrow = [k for k in chunks if k.startswith("Chunk")]
        wide = [k for k in chunks if not k.startswith("Chunk")]
        seen = {}
        for k in centers: bind(k, core)
        bind("ConcreteLedger28", core + centers)
        for k in chunks:
            b = R[k]["binding"]; inp = b["inputs"]
            need(b["kind"] == "chunk", "chunk kind " + k)
            bind(k, core + [centers[int(k[-4:]) // 50]])
            for q in (inp if isinstance(inp, list) else inp["rows"]):
                i = q["index"]
                need(i in rows and i not in seen and all(q.get(a) == v for a, v in rows[i].items()),
                     "chunk row " + str(i))
                seen[i] = k
        need(set(seen) == set(range(2400)), "row coverage")
        for i, k in enumerate(shards):
            b = R[k]["binding"]
            need(b["kind"] == "shard" and b["inputs"]["block"] == i, "shard scope " + k)
            sub = [c for c in chunks if int(c[-4:]) // 50 == i]
            need(all(seen[j] in sub for j in range(i*50, i*50+50)), "shard row scope " + k)
            bind(k, core + [centers[i]] + sub)
        ports = ["SignedReturnJoint72", "ReturnFloquet72", "ReturnInterior72", "ReturnLedger72"]
        pdeps = core + [k for k in ("SectionSimplicity", "ConcreteLedger28") if k not in core]
        for k in ports:
            if k == "ReturnLedger72": pdeps += centers
            bind(k, pdeps); pdeps = pdeps + [k]
        for i, k in enumerate(groups):
            b = R[k]["binding"]
            need(b["scope"] == {"group": i, "blocks": list(range(4*i, 4*i+4))}, "group scope " + k)
            bind(k, ["ConcreteLedger28"] + shards[4*i:4*i+4])
        final_deps = core + centers + ["ConcreteLedger28"] + ports + shards + narrow + wide + groups
        need(len(final_deps) == len(set(final_deps)) == 897 and set(final_deps) == set(N) - {"VerifiedReturn57"},
             "final dependency coverage")
        bind("VerifiedReturn57", final_deps)
        need(len(dep_report) == len(N), "dependency report coverage")
        fb = R["VerifiedReturn57"]["binding"]; fr = R["VerifiedReturn57"]["result"]
        need(fb["source_sha256"] == "df91c75132d4aa752ca683b27a1301567b68a750b4d7bc7781fcafa5cceb4cf7"
             and fr["olean_sha256"] == "bcdc1e08e7ae3c548bacbc4128db09f62975a4a835062cf0237210b6996c5675"
             and set(fr["roots"]) == {ROOT} and set(fr["roots"][ROOT]) == ALLOWED, "final root")
        critical = [k for k in N if k in shards or k in groups or k in ports or k == "VerifiedReturn57"]
        for k in critical:
            d = "work/" + N[k]["directory"] + "/"
            need(sha(read(d + k + ".olean")) == R[k]["result"]["olean_sha256"], "critical olean " + k)
        for k in ports + ["VerifiedReturn57"]:
            d = "work/" + N[k]["directory"] + "/"
            selected["modules/" + k + ".lean"] = read(d + k + ".lean")
            selected["modules/" + k + ".receipt.json"] = read(d + "receipt.json")
            selected["modules/" + k + ".lean.log"] = read(d + "lean.log")
        ax = json.loads(read("assurance/transitive-axioms.json"))
        lean_log = read("assurance/audit-lean.log")
        need(len(ax) == 16 and all(set(v) == ALLOWED for v in ax.values())
             and axiom_log(lean_log) == {k: set(v) for k, v in ax.items()}, "transitive axiom audit")
        need(set(ax) == {ROOT} | {a for k in ports for a in R[k]["result"]["roots"]}, "port root audit")
        for fn in ("Audit.lean", "audit-lean.log", "audit-run.json", "transitive-axioms.json",
                   "conclusion-definition.lean.txt", "theorem-statement.txt", "analytical-boundaries.md",
                   "audit-attempt1.json", "audit-attempt1.log", "audit-attempt1.lean", "verdict.json"):
            selected["historical/" + fn] = read("assurance/" + fn)
        selected["policy.json"] = policy_raw
        selected["root_statement.txt"] = read(F + "root_statement.txt")
        selected["evidence-index.json"] = idx_raw
        for n in (n for n in names if n.startswith(GBASE)):
            selected["git-checkpoint/" + n[len(GBASE):]] = read(n)
        observations = dict(checkpoint=HEAD, baseline=BASE, archive_sha256=ZIP_SHA, archive_bytes=nbytes,
            git_checkpoint_blobs=git_count, git_bound_formal_files=len(files), signed_rows=len(rows),
            signed_nodes=len(N), legacy_core_prefixes=90, dependency_bindings=len(dep_report),
            final_dependency_count=len(final_deps), shards=len(shards), groups=len(groups),
            artifact_manifest_entries=len(all_artifacts), critical_olean_rehashed=len(critical),
            source_and_log_hashes_rechecked=True, historical_full_package_verification=historical,
            final_source_sha256=fb["source_sha256"], final_olean_sha256=fr["olean_sha256"],
            final_kernel=fr, ports={k: R[k]["result"]["roots"] for k in ports})
    dest = OUT / "evidence" / "preserved"
    for name, raw in selected.items():
        need(safe(name), "output path")
        p = dest / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(raw)
    (OUT / "evidence" / "dependency-bindings.json").write_text(json.dumps(dep_report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "evidence" / "preserved-observations.json").write_text(json.dumps(observations, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("Preserved evidence verified", json.dumps({k: v for k, v in observations.items()
          if k not in {"final_kernel", "ports", "historical_full_package_verification"}}), flush=True)

if __name__ == "__main__":
    main()
