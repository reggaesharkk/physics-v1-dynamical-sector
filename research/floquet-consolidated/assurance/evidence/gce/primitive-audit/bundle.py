#!/usr/bin/env python3
"""Create and verify a private, non-overwriting Floquet evidence archive."""
import argparse
import hashlib
import io
import json
import os
import shutil
import stat
import tarfile
from pathlib import Path

STREAM = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
CATALOG = "38a0df018c37ea4f74858f90a91daca6d17f9241b30e5a699a44fab25a7056e8"
ROOT = "FloquetConcreteLedger.verified_floquet_return"
RUN_FILES = {"status.json", "strict.json", "nanoda.log", "export.log",
             "nanoda.rss", "export.rss"}
PACKAGE_FILES = ('audit.py', 'audit_v2.py', 'audit_v3.py', 'proof_support.py', 'binder_support.py', 'build_binder_shells.py', 'binder-shells.json', 'catalog.json', 'reference.ndjson', 'PrimitiveReference.lean', 'make_reference.py', 'roots.json', 'nanoda-source-audit.json', 'ProofRelevance.lean', 'proof-relevance.log', 'proof-shells.json', 'build_shells.py', 'test_v3.py', 'bundle.py', 'verify_package.py', 'run_vm.sh', 'README.md', 'test-results.txt', 'manifest.json')
SHELLS = "30931b04ddf3aa4dfc7e557239105adcdad3730f631313c8aa41b7f093ebd23c"

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h.update(b)
    return h.hexdigest()

class Reader:
    def __init__(self, f):
        self.f, self.h, self.n = f, hashlib.sha256(), 0
    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        self.n += len(b)
        return b

def collect(home, package, audit_result):
    base = home / "full-7bb6f13"
    receipt = json.loads((base / "ACCEPT.json").read_bytes())
    need(receipt["status"] == "ACCEPT" and receipt["identity"]["root"] == ROOT
         and receipt["identity"]["checkpoint"] == "7bb6f1328c5020e707f7250e0bdb5317b4d76f93"
         and receipt["nanoda"]["exit"] == 0 and receipt["stream"]["sha256"] == STREAM,
         "acceptance identity mismatch")
    need(receipt["policy"]["permitted_axioms"] == ["Classical.choice", "Quot.sound", "propext"]
         and receipt["policy"]["unpermitted_axiom_hard_error"]
         and not receipt["policy"]["unsafe_permit_all_axioms"], "axiom policy mismatch")
    need(sha(home / "Full57.py") == receipt["identity"]["driver"], "driver hash mismatch")
    export = json.loads((base / "export.json").read_bytes())
    need(export["identity"] == receipt["identity"] and export["stream"]["sha256"] == STREAM,
         "export receipt mismatch")
    files = [(base / n, "full-7bb6f13/" + n)
             for n in ("ACCEPT.json", "export.json", "final.ndjson")]
    files.append((home / "Full57.py", "Full57.py"))
    found = False
    for d in sorted(base.iterdir()):
        if d.is_dir() and not d.is_symlink() and d.name.isdigit():
            for p in sorted(d.iterdir()):
                if p.name in RUN_FILES and p.is_file() and not p.is_symlink():
                    files.append((p, "full-7bb6f13/" + d.name + "/" + p.name))
            log = d / "nanoda.log"
            cfg = d / "strict.json"
            if log.is_file() and cfg.is_file() and sha(log) == receipt["nanoda"]["log_sha256"]:
                need(json.loads(cfg.read_bytes()) == receipt["policy"], "checker config mismatch")
                need("no typechecker errors" in log.read_text(encoding="utf-8"), "checker success marker missing")
                found = True
    need(found, "matching Nanoda log and configuration missing")
    for n in PACKAGE_FILES:
        files.append((package / n, "primitive-audit/" + n))
    need(sha(package / "catalog.json") == CATALOG, "catalog mismatch")
    need(sha(package / "proof-shells.json") == SHELLS, "proof shells mismatch")
    need(audit_result is not None, "MATCH audit result required")
    if audit_result:
        d = json.loads(audit_result.read_bytes())
        need(d["status"] == "MATCH" and d["stream_sha256"] == STREAM
             and d["catalog_sha256"] == CATALOG
             and d["comparison"] == "certified-binder-proof-irrelevance-v3"
             and d["proof_shells_sha256"] == SHELLS
             and d["audit_v3_sha256"] == sha(package / "audit_v3.py")
             and d["binder_shells_sha256"] == sha(package / "binder-shells.json")
             and d["package_manifest_sha256"] == sha(package / "manifest.json"),
             "primitive audit result mismatch")
        files.append((audit_result, "primitive-audit/result.json"))
    for p, _ in files:
        need(p.is_file() and not p.is_symlink(), "missing or nonregular file: " + str(p))
    return files

def create(home, package, out, result=None):
    files = collect(home, package, result)
    need(out.parent.is_dir() and not out.exists(), "output exists or parent missing")
    sidecar = out.with_name(out.name + ".sha256")
    need(not sidecar.exists(), "checksum output already exists")
    partial = out.with_name(out.name + ".partial")
    need(not partial.exists(), "partial output already exists")
    total = sum(p.stat().st_size for p, _ in files)
    need(shutil.disk_usage(out.parent).free > total + (128 << 20), "insufficient free disk")
    manifest = {}
    fd = os.open(partial, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as out_file:
        with tarfile.open(fileobj=out_file, mode="w|gz", compresslevel=1) as tar:
            for p, arc in files:
                before = p.stat()
                need(stat.S_ISREG(before.st_mode), "not regular: " + arc)
                info = tarfile.TarInfo(arc)
                info.size, info.mode, info.mtime = before.st_size, 0o600, int(before.st_mtime)
                with p.open("rb") as f:
                    r = Reader(f)
                    tar.addfile(info, r)
                after = p.stat()
                need(r.n == before.st_size and before.st_size == after.st_size
                     and before.st_mtime_ns == after.st_mtime_ns, "file changed: " + arc)
                manifest[arc] = {"bytes": r.n, "sha256": r.h.hexdigest()}
            need(manifest["full-7bb6f13/final.ndjson"]["sha256"] == STREAM,
                 "export hash mismatch")
            receipt = json.loads((home / "full-7bb6f13/ACCEPT.json").read_bytes())
            need(manifest["Full57.py"]["sha256"] == receipt["identity"]["driver"], "driver changed")
            need(any(k.endswith("/nanoda.log") and v["sha256"] == receipt["nanoda"]["log_sha256"]
                     for k, v in manifest.items()), "checker log changed")
            raw = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
            info = tarfile.TarInfo("MANIFEST.json")
            info.size, info.mode = len(raw), 0o600
            tar.addfile(info, io.BytesIO(raw))
    verify(partial, manifest)
    if os.name == "nt":
        os.rename(partial, out)  # Windows rename refuses an existing destination.
    else:
        os.link(partial, out)  # Atomic no-clobber on the VM filesystem.
        partial.unlink()
    digest = sha(out)
    sidecar = out.with_name(out.name + ".sha256")
    with sidecar.open("x", encoding="ascii") as f:
        f.write(digest + "  " + out.name + "\n")
    return digest

def verify(path, expected):
    actual, manifest = {}, None
    with tarfile.open(path, mode="r|gz") as tar:
        for member in tar:
            need(member.isfile() and member.name not in actual and manifest is None,
                 "invalid or duplicate archive member")
            f = tar.extractfile(member)
            if member.name == "MANIFEST.json":
                manifest = json.load(f)
                continue
            need(member.name in expected, "unexpected archive member")
            r = Reader(f)
            while r.read(8 << 20):
                pass
            actual[member.name] = {"bytes": r.n, "sha256": r.h.hexdigest()}
    need(manifest == expected == actual, "archive verification failed")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--audit-result", type=Path)
    a = p.parse_args()
    print("Verified SHA-256", create(Path.home(), Path(__file__).resolve().parent,
                                    a.out.resolve(), a.audit_result))

if __name__ == "__main__":
    main()

