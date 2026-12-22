"""Verify the current package and reconstruct the original v47a manifest."""
import hashlib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
HISTORY = ROOT / 'evidence' / 'history' / 'v47a-source'
OLD_FILES = {'FloquetAnalysis.lean', 'lakefile.lean', 'IntervalCorrespondence.lean',
             'Transcendental.lean'}


def entries(path):
    seen = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        p = PurePosixPath(name)
        if (len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest)
                or p.is_absolute() or '..' in p.parts or '\\' in name or name in seen):
            raise ValueError('invalid manifest entry')
        seen.add(name)
        yield digest, name


def verify(manifest, historical=False):
    count = 0
    for expected, name in entries(ROOT / manifest):
        path = (HISTORY if historical and name in OLD_FILES else ROOT) / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('hash mismatch: ' + name)
        count += 1
    return count


if __name__ == '__main__':
    print('Current files verified', verify('SHA256SUMS-v47b'))
    print('Historical files verified', verify('SHA256SUMS', historical=True))
