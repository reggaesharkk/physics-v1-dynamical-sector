"""Lossless, bounded streaming storage for signed Lean objects."""
import hashlib
from pathlib import Path
import zlib

MAX_BYTES = 128 * 1024 * 1024
CHUNK = 64 * 1024


def check(ok, message):
    if not ok:
        raise ValueError(message)


def unpack(path, expected_sha, expected_size, output=None):
    check(isinstance(expected_size, int) and 0 < expected_size <= MAX_BYTES, 'object size')
    check(path.is_file() and not path.is_symlink(), 'object path')
    decoder, digest, size = zlib.decompressobj(), hashlib.sha256(), 0

    def consume(data):
        nonlocal size
        size += len(data)
        check(size <= expected_size, 'decompressed size')
        digest.update(data)
        if output is not None:
            output.write(data)

    with path.open('rb') as stream:
        while block := stream.read(CHUNK):
            while block:
                consume(decoder.decompress(block, 1024 * 1024))
                check(not decoder.unused_data, 'trailing compressed data')
                block = decoder.unconsumed_tail
    consume(decoder.flush())
    check(decoder.eof and not decoder.unused_data and size == expected_size and
          digest.hexdigest() == expected_sha, 'object digest')


def pack(source, destination):
    check(source.is_file() and not source.is_symlink(), 'source object path')
    size = source.stat().st_size
    check(0 < size <= MAX_BYTES, 'source object size')
    encoder, digest = zlib.compressobj(6), hashlib.sha256()
    with source.open('rb') as inp, destination.open('xb') as out:
        while block := inp.read(CHUNK):
            digest.update(block)
            out.write(encoder.compress(block))
        out.write(encoder.flush())
    raw_sha = digest.hexdigest()
    unpack(destination, raw_sha, size)
    return raw_sha, size


def materialize(source, target, raw_sha, size):
    check(not target.is_symlink(), 'target symlink')
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        check(target.is_file() and target.stat().st_size == size, 'existing target size')
        with target.open('rb') as stream:
            check(hashlib.file_digest(stream, 'sha256').hexdigest() == raw_sha, 'existing target digest')
        return
    created = False
    try:
        with target.open('xb') as out:
            created = True
            unpack(source, raw_sha, size, out)
    except BaseException:
        if created:
            target.unlink(missing_ok=True)
        raise
