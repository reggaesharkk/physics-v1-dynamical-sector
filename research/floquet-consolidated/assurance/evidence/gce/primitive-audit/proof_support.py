"""Canonical shells for two Lean-certified proof-valued definitions."""
import audit

PRIVATE = (
    ("_private", "Init", "Data", "Nat", "Basic", 0, "Nat", "le", "dest", "match_1_1"),
    ("_private", "Init", "Data", "Nat", "Basic", 0, "Nat", "add_le_add_left", "match_1_1"),
)

def shell(scan, name):
    kind, obj = scan.records[name]
    audit.require(kind == "def" and obj.get("safety") == "safe" and "value" in obj,
                  "expected safe definition " + audit.shown(name))
    th = scan.expr(obj["type"])[0]
    vh = scan.expr(obj["value"])[0]
    try:
        scan.records[name] = (kind, {k: v for k, v in obj.items() if k != "value"})
        sh = scan.declaration(name)[0]
    finally:
        scan.records[name] = (kind, obj)
    return {"shell_sha256": sh, "type_sha256": th, "value_sha256": vh}

