"""Explicitly regenerate the consolidated package manifest after reviewed edits."""
import argparse
import hashlib
from pathlib import Path
H=Path(__file__).resolve().parent
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
    return h.hexdigest()
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--write",action="store_true",required=True)
    a.parse_args()
    entries=[]
    for p in sorted(H.rglob("*")):
        if p.is_symlink():raise ValueError("symlink "+str(p))
        if p.is_file() and p!=H/"SHA256SUMS":
            entries.append(digest(p)+"  "+p.relative_to(H).as_posix()+"\n")
    (H/"SHA256SUMS").write_bytes("".join(entries).encode())
    print("Wrote",len(entries),"entries")
