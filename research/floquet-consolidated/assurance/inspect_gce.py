import hashlib, json, re, tarfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ARCHIVE = Path(r"C:\Users\Asus\Documents\Codex\Floquet-private-v3-7bb6f13\floquet-7bb6f13-private-v3.tar.gz")
ARCHIVE_SHA = "96c215ad5d4e2141eaefd6c736bb3486df0c1c851a8238f88cb81314f62ef88a"
STREAM_SHA = "98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc"
RECEIPT_SHA = "469ffc2029a3942ba47afd747f6a531f8a180feef3d590c4b2c8cf3465031b26"
LOG_SHA = "c7f05778a787e77dc397fa211854638fb0403cf97ce24af252eee4f9c0ba314d"

def require(x, message):
    if not x:
        raise ValueError(message)

def sha(b):
    return hashlib.sha256(b).hexdigest()

class HashReader:
    def __init__(self, f):
        self.f, self.h, self.size = f, hashlib.sha256(), 0
    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        self.size += len(b)
        return b

def safe(n):
    p = PurePosixPath(n)
    return bool(n) and not p.is_absolute() and ".." not in p.parts and "\\" not in n and ":" not in n and p.as_posix() == n

def main():
    actual, small, root_records, ns, root_ids = {}, {}, [], set(), set()
    name_rx = re.compile(rb'\{"in":(\d+),"str":\{"pre":(\d+),"str":"(FloquetConcreteLedger|verified_floquet_return)"\}\}')
    thm_rx = re.compile(rb'\{"thm":\{[^\n]{0,4096}?"name":(\d+),')
    stream_meta, tail = None, b""
    with ARCHIVE.open("rb") as raw:
        reader = HashReader(raw)
        with tarfile.open(fileobj=reader, mode="r|gz") as tar:
            for member in tar:
                n = member.name
                require(member.isfile() and safe(n) and n not in actual, "unsafe or duplicate member " + n)
                h, count, parts = hashlib.sha256(), 0, []
                is_stream = n == "full-7bb6f13/final.ndjson"
                require(is_stream or member.size <= 8 * 1024 * 1024, "unexpected large member " + n)
                with tar.extractfile(member) as f:
                    for block in iter(lambda: f.read(8 << 20), b""):
                        h.update(block)
                        count += len(block)
                        if not is_stream:
                            parts.append(block)
                            continue
                        if stream_meta is None:
                            stream_meta = json.loads(block.split(b"\n", 1)[0])["meta"]
                        data = tail + block
                        for m in name_rx.finditer(data):
                            if m.end() <= len(tail):
                                continue
                            idx, pre = int(m[1]), int(m[2])
                            if m[3] == b"FloquetConcreteLedger" and pre == 0:
                                ns.add(idx)
                            elif m[3] == b"verified_floquet_return" and pre in ns:
                                root_ids.add(idx)
                        if root_ids:
                            for m in thm_rx.finditer(data):
                                if m.end() > len(tail) and int(m[1]) in root_ids:
                                    root_records.append(int(m[1]))
                        tail = data[-256:]
                require(count == member.size, "member length " + n)
                actual[n] = {"bytes": count, "sha256": h.hexdigest()}
                if not is_stream:
                    small[n] = b"".join(parts)
        for _ in iter(lambda: reader.read(8 << 20), b""):
            pass
        require(reader.h.hexdigest() == ARCHIVE_SHA, "GCE archive SHA-256")
        archive_bytes = reader.size
    manifest_raw = small.pop("MANIFEST.json")
    manifest = json.loads(manifest_raw)
    actual.pop("MANIFEST.json")
    require(manifest == actual, "GCE internal manifest mismatch")
    require(actual["full-7bb6f13/final.ndjson"]["sha256"] == STREAM_SHA, "export hash")
    require(actual["full-7bb6f13/ACCEPT.json"]["sha256"] == RECEIPT_SHA, "accept receipt hash")
    require(actual["full-7bb6f13/1797839955948934953/nanoda.log"]["sha256"] == LOG_SHA, "Nanoda log hash")
    require(len(root_records) == 1, "exact theorem record count " + str(len(root_records)))
    require(stream_meta["lean"]["githash"] == "eb6cafb7290e8bd5f2937522d8d804f58f02bafc"
            and stream_meta["format"]["version"] == "3.1.0"
            and stream_meta["exporter"]["version"] == "3.1.0", "export metadata")
    small["MANIFEST.json"] = manifest_raw
    dest = HERE / "evidence" / "gce"
    for n, b in small.items():
        f = dest / n
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b)
    observation = dict(archive_sha256=ARCHIVE_SHA, archive_bytes=archive_bytes,
                       verified_members=len(actual), stream=actual["full-7bb6f13/final.ndjson"],
                       metadata=stream_meta, exact_theorem_records=len(root_records),
                       theorem_name_indices=sorted(set(root_records)))
    (HERE / "evidence" / "gce-stream-binding.json").write_text(
        json.dumps(observation, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("GCE evidence verified", json.dumps(observation), flush=True)

if __name__ == "__main__":
    main()
