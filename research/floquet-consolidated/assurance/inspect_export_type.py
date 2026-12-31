import hashlib, json, re, tarfile
from array import array
from pathlib import Path
OUT = Path(__file__).resolve().parent
ARCHIVE = Path(r"C:\Users\Asus\Documents\Codex\Floquet-private-v3-7bb6f13\floquet-7bb6f13-private-v3.tar.gz")
STREAM = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
TYPE_INDEX = 6421002
def need(x, msg):
    if not x: raise ValueError(msg)
def main():
    obs = json.loads((OUT / "evidence/gce-stream-binding.json").read_bytes())
    target, = obs["theorem_name_indices"]
    name_rx = re.compile(rb'\{"in":(\d+),"str":\{"pre":(\d+),"str":"(FloquetReturnData|sectionPeriodicReturnSimpleConclusion|FloquetBridge|nominalTime|HMul|hMul|OfNat|ofNat|Real|Nat)"\}\}')
    root_rx = re.compile(rb'\{"thm":\{[^\n]{0,4096}?"name":' + str(target).encode() + rb',')
    names, tags, aa, bb = {}, array("B"), array("I"), array("I")
    h, size, tail, record = hashlib.sha256(), 0, b"", None
    with tarfile.open(ARCHIVE, "r|gz") as tar:
        for m in tar:
            if m.name != "full-7bb6f13/final.ndjson": continue
            with tar.extractfile(m) as f:
                for line in f:
                    h.update(line); size += len(line)
                    if line.startswith(b'{"in":'):
                        x = name_rx.fullmatch(line.rstrip(b"\r\n"))
                        if x: names[int(x[1])] = (int(x[2]), x[3].decode())
                    if b'"ie":' not in line: continue
                    d = json.loads(line)
                    if "ie" not in d: continue
                    i = d["ie"]
                    need(i == len(tags), "expression index ordering")
                    tag = a = b = 0
                    if "app" in d: tag, a, b = 1, d["app"]["fn"], d["app"]["arg"]
                    elif "const" in d: tag, a = 2, d["const"]["name"]
                    elif "natVal" in d:
                        v = str(d["natVal"])
                        tag, a = 3, int(v) if len(v) < 10 else 4294967295
                    tags.append(tag); aa.append(a); bb.append(b)
                    if i == TYPE_INDEX: break
                need(len(tags) == TYPE_INDEX+1, "type expression index")
                for block in iter(lambda: f.read(8 << 20), b""):
                    h.update(block); size += len(block)
                    data = tail + block
                    for x in name_rx.finditer(data):
                        if x.end() > len(tail): names[int(x[1])] = (int(x[2]), x[3].decode())
                    if record is None:
                        match = root_rx.search(data)
                        if match:
                            end = data.find(b"\n", match.end())
                            need(end >= 0, "root record split")
                            record = json.loads(data[match.start():end])["thm"]
                    tail = data[-8192:]
            break
    need(h.hexdigest() == STREAM and size == 3662651274 and record is not None
         and record["type"] == TYPE_INDEX and record["name"] == target, "stream/root binding")
    def label(i):
        if i not in names: return "#" + str(i)
        p, s = names[i]
        return s if p == 0 else label(p) + "." + s
    def spine(i):
        args = []
        while tags[i] == 1:
            args.append(bb[i]); i = aa[i]
        args.reverse()
        return (label(aa[i]) if tags[i] == 2 else "natVal:" + str(aa[i]) if tags[i] == 3 else "other"), args
    head, args = spine(TYPE_INDEX)
    need(head == "FloquetReturnData.sectionPeriodicReturnSimpleConclusion" and len(args) == 1, "conclusion head")
    mul, ma = spine(args[0])
    need(mul == "HMul.hMul" and len(ma) == 6, "multiplication shape")
    real_types = [spine(x)[0] for x in ma[:3]]
    literal, la = spine(ma[4]); nominal, na = spine(ma[5])
    need(real_types == ["Real", "Real", "Real"] and literal == "OfNat.ofNat" and len(la) == 3
         and spine(la[1])[0] == "natVal:2400" and nominal == "FloquetBridge.nominalTime" and not na,
         "literal and nominal time shape")
    detail = dict(root_name_index=target, root_type_expression_index=TYPE_INDEX,
                  conclusion=head, multiplication=mul, multiplication_types=real_types,
                  numeral_constructor=literal, numeral=2400, nominal_time=nominal,
                  stream_sha256=STREAM, result="MATCH",
                  scope="Syntactic export type spine. Typeclass instance arguments remain bound by the pinned exporter and kernel.")
    (OUT / "evidence/export-type-shape.json").write_text(json.dumps(detail, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(detail), flush=True)
if __name__ == "__main__": main()
