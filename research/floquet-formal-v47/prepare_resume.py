"""Preserve incomplete row directories before a single-writer campaign resumes."""
import argparse
from pathlib import Path
import re
import uuid


def prepare(out):
    if out.is_symlink():
        raise ValueError('output must not be a symlink')
    rows = out / 'rows'
    if rows.is_symlink():
        raise ValueError('rows must not be a symlink')
    if not rows.exists():
        return 0
    moved = 0
    for row in sorted(rows.iterdir()):
        if (row.is_symlink() or not row.is_dir() or not re.fullmatch(r'\d{4}', row.name)
                or not 0 <= int(row.name) < 2400 or any(p.is_symlink() for p in row.iterdir())):
            raise ValueError('unexpected row entry')
        if (row / 'receipt.json').exists():
            continue  # The campaign verifies completed receipts before using them.
        archive = out / 'interrupted'
        if archive.is_symlink():
            raise ValueError('interrupted archive must not be a symlink')
        archive.mkdir(exist_ok=True)
        row.rename(archive / (row.name + '-' + str(uuid.uuid4())))
        moved += 1
    return moved


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    print('PRESERVED INCOMPLETE ROWS', prepare(p.parse_args().out))
