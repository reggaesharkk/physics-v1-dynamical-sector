"""Compute the shell obtained by changing only two outer binder annotations."""
import json
import audit
from proof_support import PRIVATE, shell

def outer_forall(scan, index):
    scan.file.seek(scan.offsets[index])
    d = json.loads(scan.file.readline())
    audit.require(d["ie"] == index and "forallE" in d, "expected forallE")
    return d["forallE"]

def variant_shell(scan, name):
    audit.require(name in PRIVATE, "not an approved private helper")
    kind, obj = scan.records[name]
    root = obj["type"]
    first = outer_forall(scan, root)
    second = outer_forall(scan, first["body"])
    audit.require(first["binderInfo"] == second["binderInfo"] == "default",
                  "unexpected reference annotations")
    tail = scan.expr(second["body"])[0]
    tail = audit.digest(["forallE", "implicit", scan.expr(second["type"])[0], tail])
    alternate = audit.digest(["forallE", "implicit", scan.expr(first["type"])[0], tail])
    original_expr = scan.expr
    audit.require(root != obj["value"], "type and value share an index")
    def replacement(i):
        h, deps = original_expr(i)
        return (alternate, deps) if i == root else (h, deps)
    scan.expr = replacement
    try:
        result = shell(scan, name)
    finally:
        scan.expr = original_expr
    audit.require(result["type_sha256"] == alternate, "variant type hash")
    return result
