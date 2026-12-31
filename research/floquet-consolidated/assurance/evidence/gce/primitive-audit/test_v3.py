#!/usr/bin/env python3
"""Small structural controls. Synthetic edits are not checked Lean proofs."""
import json
import tempfile
from pathlib import Path
import audit
import audit_v3
from binder_support import outer_forall
from proof_support import PRIVATE

P = Path(__file__).resolve().parent
catalog = json.loads((P / "catalog.json").read_bytes())
binders = audit_v3.binder_rows()
names = {tuple(r["name"]) for r in catalog["rows"]}

def fresh(path=P / "reference.ndjson"):
    return audit.Scan(path, names)

s = fresh()
r = audit_v3.compare(s, catalog, binders)
assert not r["unresolved"] and not r["proof_irrelevance_used"]
print("PASS exact reference")
first = s.records[PRIVATE[0]][1]["type"]
second = outer_forall(s, first)["body"]
assert outer_forall(s, second)["binderInfo"] == "default"
s.file.close()
source = (P / "reference.ndjson").read_bytes().splitlines(keepends=True)

def mutated(indices, annotation):
    result = []
    for line in source:
        if b'"ie":' in line:
            d = json.loads(line)
            if d["ie"] in indices:
                d["forallE"]["binderInfo"] = annotation
                line = json.dumps(d, separators=(",", ":")).encode() + b"\n"
        result.append(line)
    return b"".join(result)

with tempfile.TemporaryDirectory() as td:
    f = Path(td) / "synthetic.ndjson"
    for indices, annotation, expected in [
        ({first, second}, "implicit", "two_outer_implicit"),
        ({first}, "implicit", None),
        ({first, second}, "strictImplicit", None),
    ]:
        f.write_bytes(mutated(indices, annotation))
        t = fresh(f)
        for n in PRIVATE:
            assert audit_v3.classify(t, n, binders[n])[0] == expected
        t.file.close()
        print("PASS annotation control", annotation, len(indices), expected)

t = fresh()
n = PRIVATE[0]
kind, obj = t.records[n]
t.records[n] = (kind, {**obj, "value": obj["type"]})
assert audit_v3.classify(t, n, binders[n])[0] == "reference"
print("PASS proof body difference confined to certified helper")
t.records[n] = (kind, {**obj, "hints": {"unexpected": True}})
assert audit_v3.classify(t, n, binders[n])[0] is None
print("PASS changed helper metadata rejected")
t.file.close()
t = fresh()
n = ("Nat", "add")
kind, obj = t.records[n]
t.records[n] = (kind, {**obj, "value": obj["type"]})
r = audit_v3.compare(t, catalog, binders)
assert len(r["unresolved"]) == 1 and not r["proof_irrelevance_used"]
t.file.close()
print("PASS changed arithmetic definition rejected")
