"""Extract the final affine center and offset from the authenticated checkpoint."""
import argparse
from pathlib import Path
import sys


def literal(value):
    if not isinstance(value, list) or len(value) != 3 or any(
        not isinstance(p, list) or len(p) != 2 or any(type(x) is not int for x in p) or p[0] > p[1]
        for p in value):
        raise ValueError('invalid vector')
    return '['+', '.join(f'({a}, {b})' for a, b in value)+']'


def render(data):
    if len(data['records']) != 2400 or data['records'][-1]['k'] != 2399 or data['bits'] != 192:
        raise ValueError('unexpected ledger')
    row = data['records'][-1]
    return ('import ReturnData\n\nnamespace FloquetReturnData\nopen FloquetV45\n'
        f'def centerLast : Vec := {literal(row["next_center"])}\n'
        f'def offsetLast : Vec := {literal(row["next_dx"])}\n'
        'def centerEndBox : Vec := va centerLast offsetLast\n'
        'end FloquetReturnData\n')


def main():
    p = argparse.ArgumentParser()
    for n in ('project', 'checkpoint', 'out', 'manifest'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    sys.path.insert(0, str(a.project.resolve()))
    from generate import Dataset, CHECKPOINT, canonical, sha, require
    require(not a.out.exists() and not a.manifest.exists(), 'output exists')
    ds = Dataset(a.checkpoint)
    try:
        raw = render(ds.data).encode()
        a.out.write_bytes(raw)
        a.manifest.write_bytes(canonical(dict(checkpoint_sha256=CHECKPOINT, index=2399,
            input_row_sha256=ds.input_hash(2399), source_sha256=sha(raw)))+b'\n')
    finally:
        ds.close()


if __name__ == '__main__':
    main()
