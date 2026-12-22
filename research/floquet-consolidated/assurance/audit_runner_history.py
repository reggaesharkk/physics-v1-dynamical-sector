import hashlib, json, subprocess, zipfile
from collections import defaultdict
from pathlib import Path
OUT = Path(__file__).resolve().parent
P = Path(r"C:\Users\Asus\Documents\Codex\2026-12-16\physics-v1-5-colab-formal-verification\work\v47\preservation-7bb6f13")
W = P.parent / "closure67-worktree"
HEAD = "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
INDEX = "c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf"
def git(*args, data=None):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(W), *args], input=data)
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok, msg):
    if not ok: raise ValueError(msg)
def main():
    with zipfile.ZipFile(P / "Floquet-closure-7bb6f13.zip") as z:
        raw = z.read("assurance/evidence-index.json"); need(sha(raw) == INDEX, "index")
        idx = json.loads(raw); refs = defaultdict(set)
        for n in idx["nodes"]:
            b = json.loads(z.read("work/" + n["directory"] + "/receipt.json"))["payload"]["binding"]
            ident = b.get("identity", {})
            need(b.get("commit", ident.get("commit")) == idx["baseline"], "baseline " + n["module"])
            for obj in (b, ident):
                for k, v in obj.items():
                    if k.endswith("_sha256") and isinstance(v, str) and any(t in k for t in
                            ("runner", "generator", "planner", "port", "transform")):
                        refs[v].add(k)
    blobs = {}
    commits = git("rev-list", HEAD).decode().splitlines()
    for commit in commits:
        for entry in git("ls-tree", "-r", "-z", commit, "--", "research").split(b"\0"):
            if not entry: continue
            meta, path = entry.split(b"\t", 1)
            name = path.decode("utf-8")
            if "floquet" not in name.lower() or not name.endswith(".py"): continue
            mode, kind, oid = meta.decode().split()
            if mode == "100644" and kind == "blob" and oid not in blobs:
                blobs[oid] = (commit, name)
    ids = list(blobs)
    result = git("cat-file", "--batch", data=("\n".join(ids) + "\n").encode())
    pos, found = 0, {}
    for oid in ids:
        end = result.index(b"\n", pos); meta = result[pos:end].decode().split()
        need(meta[0] == oid and meta[1] == "blob", "git batch")
        length = int(meta[2]); raw = result[end+1:end+1+length]; pos = end+2+length
        h = sha(raw)
        if h in refs: found[h] = {"commit":blobs[oid][0], "path":blobs[oid][1], "git_blob":oid,
                                   "binding_fields":sorted(refs[h])}
    archived = {}
    with zipfile.ZipFile(P / "Floquet-closure-7bb6f13.zip") as z:
        manifest = dict(line.split("  ", 1)[::-1] for line in z.read("SHA256SUMS").decode().splitlines())
        for path in z.namelist():
            if not path.endswith(".py"): continue
            raw = z.read(path); h = sha(raw)
            if h in refs and h not in found:
                need(manifest.get(path) == h, "archived source manifest " + path)
                archived[h] = dict(archive_path=path, binding_fields=sorted(refs[h]))
                dest = OUT / "evidence/historical-runners"; dest.mkdir(parents=True, exist_ok=True)
                (dest / (h + ".py")).write_bytes(raw)
    missing = {k:sorted(v) for k,v in refs.items() if k not in found and k not in archived}
    report = dict(checkpoint=HEAD, commits_examined=len(commits), unique_source_blobs=len(blobs),
                  distinct_runner_related_hashes=len(refs), matched_git_blobs=found,
                  matched_archived_sources=archived, unmatched=missing)
    (OUT / "evidence/runner-history-binding.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print("Runner-related SHA-256", len(found) + len(archived), "of", len(refs), "found in Git history or archive", flush=True)
if __name__ == "__main__": main()
