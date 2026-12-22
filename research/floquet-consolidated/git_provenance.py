"""Capture and verify the Git objects binding the historical V47 file snapshot."""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = "9741c43240c5b37564cc7fc8c9f39f25b3ad6d6c"
INDEX = HERE / "remote-v47-additions.json"
SNAPSHOT = HERE / "remote-v47-git-objects.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def git_oid(kind, raw):
    return hashlib.sha1(kind.encode() + b" " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def tree_entries(raw):
    result = {}
    offset = 0
    while offset < len(raw):
        space = raw.index(b" ", offset)
        end = raw.index(b"\0", space + 1)
        mode = raw[offset:space].decode("ascii")
        name = raw[space + 1:end].decode("utf-8")
        require(name not in result and end + 21 <= len(raw), "invalid Git tree")
        result[name] = (mode, raw[end + 1:end + 21].hex())
        offset = end + 21
    return result


def blob_oid(path):
    h = hashlib.sha1(b"blob " + str(path.stat().st_size).encode() + b"\0")
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def root_tree(commit):
    line = commit.split(b"\n", 1)[0].decode("ascii")
    require(line.startswith("tree ") and len(line) == 45, "invalid Git commit tree")
    return line[5:]


def traverse(root, path, load_tree):
    parts = PurePosixPath(path).parts
    require(parts and not path.startswith("/") and ".." not in parts and "\\" not in path,
            "invalid Git path")
    oid = root
    for i, part in enumerate(parts):
        entries = load_tree(oid)
        require(part in entries, "missing Git path " + path)
        mode, oid = entries[part]
        if i < len(parts) - 1:
            require(mode == "40000", "not a Git tree " + path)
        else:
            require(mode in {"100644", "100755"}, "not a regular Git blob " + path)
    return oid


def verify_snapshot(snapshot, index, resolve):
    require(snapshot["source_commit"] == index["source_commit"] == SOURCE, "Git source identity")
    decode = lambda s: base64.b64decode(s, validate=True)
    commit = decode(snapshot["commit_base64"])
    require(git_oid("commit", commit) == SOURCE, "Git commit hash")
    trees = {}
    for oid, encoded in snapshot["trees_base64"].items():
        raw = decode(encoded)
        require(git_oid("tree", raw) == oid, "Git tree hash")
        trees[oid] = tree_entries(raw)
    used = set()
    def load(oid):
        require(oid in trees, "missing Git tree")
        used.add(oid)
        return trees[oid]
    root = root_tree(commit)
    for path, entry in index["files"].items():
        oid = traverse(root, path, load)
        require(oid == entry["git_blob"] == blob_oid(resolve(path)), "Git blob hash " + path)
    require(used == set(trees), "unused Git trees")


def capture():
    index = json.loads(INDEX.read_bytes())
    require(index["source_commit"] == SOURCE, "Git source identity")
    def read(kind, oid):
        raw = subprocess.check_output(["git", "-C", str(REPO), "cat-file", kind, oid])
        require(git_oid(kind, raw) == oid, "Git object hash")
        return raw
    commit = read("commit", SOURCE)
    trees = {}
    def load(oid):
        if oid not in trees:
            trees[oid] = read("tree", oid)
        return tree_entries(trees[oid])
    for path, entry in index["files"].items():
        require(traverse(root_tree(commit), path, load) == entry["git_blob"], "Git blob " + path)
    enc = lambda b: base64.b64encode(b).decode("ascii")
    snapshot = {"source_commit": SOURCE, "commit_base64": enc(commit),
                "trees_base64": {oid: enc(raw) for oid, raw in trees.items()}}
    SNAPSHOT.write_text(json.dumps(snapshot, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    verify_snapshot(snapshot, index, lambda p: REPO.joinpath(*PurePosixPath(p).parts))
    print("Captured", len(trees), "Git trees for", len(index["files"]), "files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true", required=True)
    parser.parse_args()
    capture()