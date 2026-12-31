"""Validate canonical row layout before running the receipt-bound campaign."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

from prepare_resume import prepare

ROOT = Path(__file__).resolve().parent


def validate_layout(out):
    if out.is_symlink():
        raise ValueError('output must not be a symlink')
    rows = out / 'rows'
    if rows.is_symlink():
        raise ValueError('rows must not be a symlink')
    if not rows.exists():
        return
    if not rows.is_dir():
        raise ValueError('rows must be a directory')
    seen = set()
    for row in rows.iterdir():
        name = row.name
        if not re.fullmatch(r'[0-9]{4}', name) or not 0 <= int(name) < 2400:
            raise ValueError('noncanonical or out-of-range row index')
        index = int(name)
        if index in seen or name != f'{index:04d}':
            raise ValueError('duplicate or noncanonical row index')
        seen.add(index)
        if row.is_symlink() or not row.is_dir() or any(p.is_symlink() for p in row.iterdir()):
            raise ValueError('unexpected row entry')


def main():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('action', choices=['run', 'verify'])
    parser.add_argument('--out', required=True, type=Path)
    args, _ = parser.parse_known_args()
    validate_layout(args.out)
    if args.action == 'run':
        prepare(args.out)
    command = [sys.executable, '-X', 'utf8', str(ROOT / 'campaign.py'), *sys.argv[1:]]
    raise SystemExit(subprocess.run(command).returncode)


if __name__ == '__main__':
    main()
