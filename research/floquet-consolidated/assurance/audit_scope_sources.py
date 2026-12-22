import base64, hashlib, json, zipfile
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
OUT = Path(__file__).resolve().parent
ZIP = Path(r"C:\Users\Asus\Documents\Codex\2026-12-16\physics-v1-5-colab-formal-verification\work\v47\preservation-7bb6f13\Floquet-closure-7bb6f13.zip")
INDEX_SHA = "c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf"
NAMES = ["LocalFlow", "FlowBridge", "CertifiedSteps", "SectionClosure", "SignedReturn", "CapFlow", "SectionDomain"]
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
def need(x, m):
    if not x: raise ValueError(m)
def main():
    p = OUT / "evidence/preserved"
    index_bytes = (p / "evidence-index.json").read_bytes()
    need(sha(index_bytes) == INDEX_SHA, "index identity")
    idx = json.loads(index_bytes)
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((p / "policy.json").read_bytes())["public_key"]))
    nodes = {n["module"]:n for n in idx["nodes"]}
    result = {}
    with zipfile.ZipFile(ZIP) as z:
        need(z.read("assurance/evidence-index.json") == index_bytes, "archive index")
        for k in NAMES:
            n = nodes[k]; base = "work/" + n["directory"] + "/"
            raw = z.read(base + k + ".lean"); rec = z.read(base + "receipt.json"); d = json.loads(rec)
            key.verify(base64.b64decode(d["signature"], validate=True), canon(d["payload"]))
            b, r = d["payload"]["binding"], d["payload"]["result"]
            need(sha(rec) == n["receipt_sha256"] and sha(raw) == n["source_sha256"] == b["source_sha256"]
                 and r["status"] == "accepted" and r["exit_code"] == 0, "source " + k)
            dest = OUT / "evidence/scope-sources"; dest.mkdir(parents=True, exist_ok=True)
            (dest / (k + ".lean")).write_bytes(raw)
            (dest / (k + ".receipt.json")).write_bytes(rec)
            result[k] = {"source_sha256":sha(raw), "receipt_sha256":sha(rec)}
    (OUT / "evidence/scope-source-index.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("Scope sources bound", len(result), flush=True)
if __name__ == "__main__": main()
