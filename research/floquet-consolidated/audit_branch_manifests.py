"""Read-only SHA-256 verification of published branch manifests using Git objects."""
import hashlib
import json
from pathlib import Path
import posixpath
import re
import subprocess

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
SNAP=json.loads((HERE/"branch-audit.json").read_bytes())
def git(*a):
    return subprocess.check_output(["git","-C",str(REPO),*a])

class Blobs:
    def __init__(self):
        self.p=subprocess.Popen(["git","-C",str(REPO),"cat-file","--batch"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.hashes={}
    def read(self,oid):
        self.p.stdin.write((oid+"\n").encode());self.p.stdin.flush()
        head=self.p.stdout.readline().split()
        if len(head)!=3 or head[1]!=b"blob":
            raise ValueError("not a blob "+oid)
        n=int(head[2]);b=self.p.stdout.read(n)
        if len(b)!=n or self.p.stdout.read(1)!=b"\n":raise ValueError("truncated blob")
        return b
    def digest(self,oid):
        if oid not in self.hashes:self.hashes[oid]=hashlib.sha256(self.read(oid)).hexdigest()
        return self.hashes[oid]
    def close(self):
        self.p.stdin.close();self.p.stdout.close();self.p.wait()

def main():
    blobs=Blobs();out={}
    try:
        for branch in SNAP["branches"]:
            sha=branch["sha"];tree={}
            for e in git("ls-tree","-r","-z",sha).split(b"\0"):
                if not e:continue
                meta,path=e.split(b"\t",1);mode,kind,oid=meta.split()
                if kind==b"blob":tree[path.decode()]=oid.decode()
            checks=[]
            for p,oid in sorted(tree.items()):
                if not p.startswith(("research/","appendix/")) or not re.search(r"/SHA256SUMS(?:_[A-Z0-9]+)?$",p):
                    continue
                errors=[];count=0
                for line in blobs.read(oid).decode("utf-8-sig").splitlines():
                    if not line.strip():continue
                    m=re.fullmatch(r"([a-fA-F0-9]{64}) [ *](.+)",line)
                    if not m:errors.append("malformed: "+line[:100]);continue
                    rel=m[2];target=posixpath.normpath(posixpath.join(posixpath.dirname(p),rel))
                    if rel.startswith("/") or target.startswith("../") or target not in tree:
                        errors.append("missing: "+target);continue
                    count+=1
                    if blobs.digest(tree[target])!=m[1].lower():errors.append("mismatch: "+target)
                checks.append(dict(manifest=p,entries=count,errors=len(errors),examples=errors[:15]))
            out[branch["name"]]=dict(head=sha,manifests=checks)
            print(branch["name"],"manifests",len(checks),"errors",sum(c["errors"] for c in checks),flush=True)
    finally:blobs.close()
    (HERE/"branch-manifest-audit.json").write_bytes((json.dumps(out,indent=2,sort_keys=True)+"\n").encode())
if __name__=="__main__":main()
