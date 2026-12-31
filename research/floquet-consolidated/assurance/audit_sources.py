import base64, hashlib, json, re
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

OUT = Path(__file__).resolve().parent
P = OUT / "evidence" / "preserved"
M = P / "modules"
G = P / "git-checkpoint"
def need(ok, msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
def port(source):
    lines = source.splitlines()
    imports = [i for i, line in enumerate(lines) if re.match(r"^import\s+", line)]
    for i in imports: lines[i] = "public " + lines[i]
    at = imports[-1] + 1 if imports else 0
    lines[at:at] = ["", "@[expose] public section", ""]
    return "module\n" + "\n".join(lines) + "\nend\n"

def main():
    key = Ed25519PublicKey.from_public_bytes(base64.b64decode(json.loads((P / "policy.json").read_bytes())["public_key"]))
    def source(name):
        raw = (M / (name + ".lean")).read_bytes()
        receipt = json.loads((M / (name + ".receipt.json")).read_bytes())
        key.verify(base64.b64decode(receipt["signature"], validate=True), canon(receipt["payload"]))
        need(sha(raw) == receipt["payload"]["binding"]["source_sha256"], "source " + name)
        return raw, receipt["payload"]["binding"]
    specs = [
        ("SignedReturnJoint53b", "SignedReturnJoint72", None),
        ("ReturnFloquet54", "ReturnFloquet72", ("SignedReturnJoint53b", "SignedReturnJoint72")),
        ("ReturnInterior55", "ReturnInterior72", ("ReturnFloquet54", "ReturnFloquet72")),
        ("ReturnLedger56", "ReturnLedger72", ("ReturnInterior55", "ReturnInterior72"))]
    result = {}
    for old, new, previous in specs:
        raw, binding = source(new)
        orig = (G / "verdict75" / (old + ".lean")).read_bytes()
        need(sha(orig) == binding["original_source_sha256"] and binding["original"][0] == old, "original " + new)
        s = orig.decode().replace("\r\n", "\n")
        if previous:
            old_imp, new_imp = previous
            needle = "import " + old_imp + "\n"
            need(s.count(needle) == 1, "import " + new)
            s = s.replace(needle, "import " + new_imp + "\n", 1)
        need(port(s).encode() == raw, "port transform " + new)
        result[new] = dict(original=old, original_sha256=sha(orig), port_sha256=sha(raw),
                           transformation="public module wrapper and import renaming")
    raw, binding = source("VerifiedReturn57")
    lines = ["import ReturnLedger56"] + [f"import CertGroup{g*200:04d}" for g in range(12)]
    lines += ["", "namespace FloquetConcreteLedger", "open FloquetV45 FloquetReturnData",
              "noncomputable section", "set_option maxHeartbeats 20000000", "",
              "theorem verified_floquet_return :",
              "    sectionPeriodicReturnSimpleConclusion ((2400:ℝ)*nominalTime) := by",
              "  apply concrete_return_if_steps", "  intro b hb",
              "  have h : b / 4 < 12 := by omega", "  generalize hg : b / 4 = g at h",
              "  have hl : 4*g ≤ b := by omega", "  have hu : b < 4*g+4 := by omega",
              "  interval_cases g"]
    lines += [f"  · exact FloquetCertGroup.G{g*200:04d}.certs b hl hu" for g in range(12)]
    lines += ["", "#print axioms verified_floquet_return", "end", "end FloquetConcreteLedger", ""]
    s = "\n".join(lines).replace("import ReturnLedger56\n", "import ReturnLedger72\n", 1)
    s = s.replace(")*nominalTime", ")*FloquetBridge.nominalTime", 1)
    s = "module\npublic " + s.replace("\nnamespace FloquetConcreteLedger\n",
           "\npublic section\nset_option autoImplicit false\nnamespace FloquetConcreteLedger\n", 1) + "end\n"
    need(s.encode() == raw, "generated final source")
    conclusion = (M / "ReturnLedger72.lean").read_text(encoding="utf-8")
    a, b = conclusion.index("def sectionPeriodicReturnSimpleConclusion"), conclusion.index("theorem validated_floquet_return_simple")
    definition = conclusion[a:b].strip() + "\n"
    need(definition == (P / "historical" / "conclusion-definition.lean.txt").read_text(encoding="utf-8").replace("\r\n", "\n"),
         "conclusion definition")
    statement = raw.decode().split("theorem verified_floquet_return :", 1)[1].split(":= by", 1)[0].strip()
    need(statement == "sectionPeriodicReturnSimpleConclusion ((2400:ℝ)*FloquetBridge.nominalTime)", "final statement")
    need(statement == (P / "historical" / "theorem-statement.txt").read_text(encoding="utf-8").strip(), "statement audit")
    result["VerifiedReturn57"] = dict(source_sha256=sha(raw), statement=statement,
                                     generated_source_matches=True, conclusion_definition_matches=True)
    (OUT / "evidence" / "source-correspondence.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("All four analytical ports and final source match their pinned transformations", flush=True)

if __name__ == "__main__": main()
