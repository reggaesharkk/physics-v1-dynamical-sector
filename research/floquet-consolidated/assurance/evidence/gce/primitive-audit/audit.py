#!/usr/bin/env python3
"""Compare exported primitive dependency cones with a pinned local Lean reference.
This is a structural comparison, not a proof of checker soundness.
"""
import argparse
import array
import hashlib
import json
import os
import time
import re
import sys
from pathlib import Path

LEAN = "eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
CATALOG = "38a0df018c37ea4f74858f90a91daca6d17f9241b30e5a699a44fab25a7056e8"
STREAM = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
REFERENCE = "d67ed6dc722d9f5d8507e590caa7a9ca01a699f98a38cf54dc04065e30e9702c".lower()
ROOTS = tuple(tuple(n.split(".")) for n in """
Nat Nat.zero Nat.succ Nat.add Nat.sub Nat.mul Nat.pow Nat.mod Nat.div
Nat.beq Nat.ble Nat.land Nat.lor Nat.xor Nat.gcd Nat.shiftLeft Nat.shiftRight
String String.mk String.ofList Char Char.ofNat List List.nil List.cons
Bool Bool.true Bool.false Quot Quot.mk Quot.lift Quot.ind eagerReduce
""".split())
DECL = ("def", "thm", "opaque", "axiom", "quot")
GROUP = ("types", "ctors", "recs")
EXPRS = {
    "sort": ("level",), "const": ("name", "levels"),
    "app": ("exprs",), "lam": ("binder",), "forallE": ("binder",),
    "letE": ("let",), "proj": ("proj",), "bvar": ("plain",),
    "natVal": ("plain",), "strVal": ("plain",),
}
IE = re.compile(rb'"ie":([0-9]+)(?:,|})')

def require(b, msg):
    if not b:
        raise ValueError(msg)

def encode(x):
    return json.dumps(x, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":")).encode("ascii")

def digest(x):
    return hashlib.sha256(encode(x)).hexdigest()

def sha_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(8 << 20), b""):
            h.update(b)
    return h.hexdigest()

def shown(n):
    return ".".join(map(str, n))

class Scan:
    def __init__(self, path, selected, progress=False):
        self.path = path
        self.names = [()]
        self.levels = [digest(["zero"])]
        self.offsets = array.array("Q")
        self.records = {}
        self.cache = {}
        self.literals = set()
        self.axioms = set()
        self.count = 0
        self.root_found = 0
        self.hash = ""
        h = hashlib.sha256()
        pos = 0
        started = time.monotonic()
        next_progress = 512 << 20
        self.file = path.open("rb")
        self.snapshot = self.identity(self.file)
        with path.open("rb") as f:
            require(self.identity(f) == self.snapshot, "input changed while opening")
            for line_no, line in enumerate(f):
                if progress and pos >= next_progress:
                    print("Scanned %.2f GiB in %.1f s" % (pos / 2**30, time.monotonic() - started),
                          file=sys.stderr, flush=True)
                    next_progress += 512 << 20
                h.update(line)
                if line_no == 0:
                    meta = json.loads(line)["meta"]
                    require(meta["lean"]["githash"] == LEAN and
                            meta["format"]["version"] == "3.1.0" and
                            meta["exporter"]["version"] == "3.1.0", "metadata mismatch")
                elif line.startswith(b'{"in":'):
                    d = json.loads(line)
                    require(d["in"] == len(self.names), "name index order")
                    if "str" in d:
                        x = d["str"]; v = x["str"]
                    else:
                        x = d["num"]; v = x["i"]
                    self.names.append(self.names[x["pre"]] + (v,))
                elif line.startswith(b'{"il":'):
                    d = json.loads(line)
                    require(d["il"] == len(self.levels), "level index order")
                    k = next(k for k in d if k != "il"); v = d[k]
                    if k == "succ": value = [k, self.levels[v]]
                    elif k in ("max", "imax"): value = [k, *[self.levels[i] for i in v]]
                    elif k == "param": value = [k, self.names[v]]
                    else: raise ValueError("unsupported level " + k)
                    self.levels.append(digest(value))
                elif b'"ie":' in line:
                    m = IE.search(line)
                    require(m is not None and int(m[1]) == len(self.offsets), "expression index order")
                    self.offsets.append(pos)
                    if b'"natVal":' in line: self.literals.add("nat")
                    if b'"strVal":' in line: self.literals.add("str")
                elif line.startswith((b'{"def":', b'{"thm":', b'{"opaque":',
                                      b'{"axiom":', b'{"quot":', b'{"inductive":')):
                    d = json.loads(line)
                    if "inductive" in d:
                        items = [(kind, obj) for kind in GROUP for obj in d["inductive"][kind]]
                    else:
                        kind = next(iter(d)); items = [(kind, d[kind])]
                    for kind, obj in items:
                        n = self.names[obj["name"]]
                        self.count += 1
                        if kind == "axiom": self.axioms.add(n)
                        if kind == "thm" and n == ("FloquetConcreteLedger", "verified_floquet_return"):
                            self.root_found += 1
                        if selected is None or n in selected:
                            require(n not in self.records, "duplicate declaration " + shown(n))
                            self.records[n] = (kind, obj)
                else:
                    raise ValueError("unknown record at byte " + str(pos))
                pos += len(line)
        require(pos > 0, "empty stream")
        self.hash = h.hexdigest()
        self.unchanged()

    @staticmethod
    def identity(f):
        st = os.fstat(f.fileno())
        return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)

    def unchanged(self):
        require(self.identity(self.file) == self.snapshot, "input changed during inspection")

    def expr(self, root):
        # Iterative postorder avoids Python recursion limits on long proof terms.
        todo = [(root, False)]
        waiting = {}
        while todo:
            i, ready = todo.pop()
            if i in self.cache:
                continue
            if not ready:
                require(0 <= i < len(self.offsets), "expression index out of range")
                self.file.seek(self.offsets[i])
                d = json.loads(self.file.readline())
                require(d["ie"] == i, "expression offset mismatch")
                k = next(k for k in d if k != "ie")
                require(k in EXPRS, "unsupported expression " + k)
                v = d[k]
                if k == "app": children = [v["fn"], v["arg"]]
                elif k in ("lam", "forallE"): children = [v["type"], v["body"]]
                elif k == "letE": children = [v["type"], v["value"], v["body"]]
                elif k == "proj": children = [v["struct"]]
                else: children = []
                require(all(0 <= c < i for c in children), "forward expression reference")
                waiting[i] = (k, v, children)
                todo.append((i, True))
                todo.extend((c, False) for c in reversed(children) if c not in self.cache)
                continue
            k, v, children = waiting.pop(i)
            deps = set()
            for c in children: deps.update(self.cache[c][1])
            ch = [self.cache[c][0] for c in children]
            if k == "sort": norm = [k, self.levels[v]]
            elif k == "const":
                n = self.names[v["name"]]; deps.add(n)
                norm = [k, n, [self.levels[u] for u in v["us"]]]
            elif k == "app": norm = [k, *ch]
            elif k in ("lam", "forallE"):
                norm = [k, v["binderInfo"], *ch]
            elif k == "letE":
                norm = [k, v["nondep"], *ch]
            elif k == "proj":
                n = self.names[v["typeName"]]; deps.add(n)
                norm = [k, n, v["idx"], *ch]
            else: norm = [k, v]
            self.cache[i] = (digest(norm), frozenset(deps))
        return self.cache[root]

    def declaration(self, n):
        kind, obj = self.records[n]
        deps = set()
        def name(i, dependency=True):
            v = self.names[i]
            if dependency: deps.add(v)
            return v
        def expr(i):
            h, ds = self.expr(i); deps.update(ds); return h
        def fields(d):
            out = {}
            for k, v in d.items():
                if k == "name": out[k] = name(v, False)
                elif k in ("type", "value", "rhs"): out[k] = expr(v)
                elif k == "levelParams": out[k] = [name(i, False) for i in v]
                elif k in ("all", "ctors"): out[k] = [name(i) for i in v]
                elif k in ("induct", "ctor"): out[k] = name(v)
                elif k == "rules": out[k] = [fields(x) for x in v]
                else: out[k] = v
            return out
        h = digest([kind, fields(obj)])
        deps.discard(n)
        return h, deps

def build(ref, dest):
    require(sha_file(ref) == REFERENCE, "reference hash mismatch")
    s = Scan(ref, None)
    catalog = {}
    for n in s.records:
        h, deps = s.declaration(n)
        catalog[n] = (h, deps)
    # Keep exactly the reference dependency cone of the primitive roots.
    need = set(); todo = list(ROOTS)
    while todo:
        n = todo.pop()
        if n in need: continue
        require(n in catalog, "reference missing " + shown(n))
        need.add(n); todo.extend(catalog[n][1] - need)
    rows = [{"name": n, "hash": catalog[n][0], "deps": sorted(catalog[n][1], key=shown)}
            for n in sorted(need, key=shown)]
    data = {"lean": LEAN, "roots": ROOTS, "reference_sha256": REFERENCE, "rows": rows}
    dest.write_bytes(encode(data) + b"\n")
    print("Reference declarations", len(s.records), "primitive cone", len(rows))
    print("Catalog SHA-256", sha_file(dest))

def check(raw, catalog_path, catalog_hash, expected_stream, full=True):
    require(sha_file(catalog_path) == catalog_hash, "catalog hash mismatch")
    c = json.loads(catalog_path.read_bytes())
    require(c["lean"] == LEAN and c["reference_sha256"] == REFERENCE and
            tuple(map(tuple, c["roots"])) == ROOTS, "catalog identity")
    rows = {tuple(r["name"]): (r["hash"], set(map(tuple, r["deps"]))) for r in c["rows"]}
    require(len(rows) == len(c["rows"]), "duplicate catalog names")
    s = Scan(raw, set(rows), progress=full)
    require(s.hash == expected_stream, "export hash mismatch")
    if full:
        require(s.root_found == 1, "exact theorem missing or duplicated")
        require(s.count == 1001529, "declaration count mismatch")
        require(s.axioms == {("Classical", "choice"), ("Quot", "sound"), ("propext",)}, "axiom set mismatch")
    present = set(s.names) & set(ROOTS)
    require(("Nat",) in present, "no Nat declaration")
    required = set(); todo = list(present)
    if "nat" in s.literals: todo += [("Nat",), ("Nat","zero"), ("Nat","succ")]
    if "str" in s.literals:
        todo += [tuple(n.split(".")) for n in
                 "String String.ofList Char Char.ofNat List List.nil List.cons".split()]
    while todo:
        n = todo.pop()
        if n in required: continue
        require(n in rows, "reference missing " + shown(n))
        required.add(n); todo.extend(rows[n][1] - required)
    missing = required - set(s.records)
    require(not missing, "missing declarations: " + ", ".join(map(shown, sorted(missing, key=shown)[:12])))
    bad = [shown(n) for n in required if s.declaration(n)[0] != rows[n][0]]
    require(not bad, "structural mismatch: " + ", ".join(sorted(bad)[:20]))
    s.unchanged()
    return {"status": "MATCH", "lean": LEAN, "stream_sha256": s.hash,
            "catalog_sha256": catalog_hash, "checked_declarations": len(required),
            "primitive_roots_present": sorted(map(shown, present)),
            "scope": "structural equality of reference primitive dependency cones"}

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("reference", type=Path); b.add_argument("catalog", type=Path)
    c = sub.add_parser("check"); c.add_argument("stream", type=Path); c.add_argument("catalog", type=Path)
    c.add_argument("--catalog-sha256", required=True)
    c.add_argument("--report", type=Path)
    a = p.parse_args()
    if a.cmd == "build": build(a.reference, a.catalog)
    else:
        require(a.catalog_sha256 == CATALOG, "unexpected catalog pin")
        report = check(a.stream, a.catalog, CATALOG, STREAM)
        if a.report:
            with a.report.open("x", encoding="utf-8") as f:
                json.dump(report, f, indent=2, sort_keys=True)
                f.write("\n")
        print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    try: main()
    except (ValueError, KeyError, IndexError, OSError, TypeError) as e:
        print("INCOMPLETE:", e, file=sys.stderr)
        sys.exit(1)



