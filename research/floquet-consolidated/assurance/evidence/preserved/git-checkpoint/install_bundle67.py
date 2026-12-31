"""Verify the pinned source manifest and install without overwriting differing files."""
import argparse, hashlib, re, shutil
from pathlib import Path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("target", type=Path, help="existing local campaign work directory")
    a = p.parse_args()
    source, target = Path(__file__).resolve().parent, a.target.resolve()
    if not target.is_dir() or source == target:
        raise SystemExit("Choose an existing separate campaign directory")
    entries = {}
    for line in (source / "MANIFEST.sha256").read_text(encoding="ascii").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_.-]+)", line)
        if not match or match[2] in entries:
            raise SystemExit("Invalid manifest")
        entries[match[2]] = match[1]
    if not entries:
        raise SystemExit("Empty manifest")
    for name, expected in entries.items():
        src, dst = source / name, target / name
        if src.is_symlink() or not src.is_file() or digest(src) != expected:
            raise SystemExit("Source hash mismatch: " + name)
        if dst.is_symlink() or (dst.exists() and (not dst.is_file() or digest(dst) != expected)):
            raise SystemExit("Existing file differs: " + name)
    for name in entries:
        if not (target / name).exists():
            shutil.copyfile(source / name, target / name)
    print("Verified", len(entries), "source files")

if __name__ == "__main__":
    main()
