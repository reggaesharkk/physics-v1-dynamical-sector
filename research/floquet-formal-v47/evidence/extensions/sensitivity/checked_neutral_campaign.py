"""Reject ambiguous filesystem layouts before checking real-step receipts."""
import argparse
from pathlib import Path
import re
import runpy
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_rows(folder):
    require(not folder.is_symlink(), 'symlinked rows directory')
    if not folder.exists():
        return
    require(folder.is_dir(), 'rows must be a directory')
    seen = set()
    for row in folder.iterdir():
        require(re.fullmatch(r'[0-9]{4}', row.name) is not None and row.is_dir() and not row.is_symlink(),
                'noncanonical row directory')
        k = int(row.name)
        require(0 <= k < 2400 and k not in seen, 'duplicate or out-of-range index')
        seen.add(k)
        require(all(not entry.is_symlink() for entry in row.iterdir()), 'symlinked row entry')


def main():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument('--rows', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args, _ = parser.parse_known_args()
    require(not args.out.is_symlink(), 'symlinked output directory')
    check_rows(args.rows)
    check_rows(args.out/'rows')
    runpy.run_path(str(Path(__file__).with_name('neutral_campaign.py')), run_name='__main__')


if __name__ == '__main__':
    main()
