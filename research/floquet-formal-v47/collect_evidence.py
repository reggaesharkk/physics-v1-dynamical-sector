"""Verify signed receipts and summarize a campaign without replaying Lean."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import campaign as c


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--summary', type=Path, required=True)
    a = p.parse_args()
    c.require(not a.summary.exists(), 'summary already exists')
    policy = json.loads((c.ROOT/'policy.json').read_text(encoding='utf-8'))
    pub = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    ds = c.Dataset(a.checkpoint)
    records, incomplete, seen = [], [], set()
    try:
        for row in sorted((a.out/'rows').iterdir()):
            c.require(row.is_dir() and not row.is_symlink() and len(row.name) == 4
                      and row.name.isdecimal(), 'unexpected row')
            k = int(row.name)
            c.require(0 <= k < 2400 and k not in seen, 'duplicate or out-of-range row')
            seen.add(k)
            if not (row/'receipt.json').exists():
                incomplete.append(k)
                continue
            raw = json.loads((row/'receipt.json').read_text(encoding='utf-8'))
            tc = raw['payload']['binding']['toolchain']
            c.require(tc['git'] == c.TOOL_GIT and 'version 4.35.0,' in tc['version'], 'toolchain')
            records.append(c.verify_record(row, ds, k, tc, pub))
    finally:
        ds.close()
    seconds = sorted(r['seconds'] for r in records)
    result = dict(schema=1, captured_utc=datetime.now(timezone.utc).isoformat(),
                  baseline_commit='b998a059d11d453e6a57ea795a77ae4b3ab7410c',
                  checkpoint_sha256=c.CHECKPOINT, accepted=len(records), required=2400,
                  accepted_indices=[r['binding']['index'] for r in records],
                  incomplete_indices=incomplete,
                  missing_indices=sorted(set(range(2400)) - {r['binding']['index'] for r in records}),
                  root_pattern='FloquetV45.RowNNNN.pilot_k_pass',
                  seconds=dict(total=round(sum(seconds), 3),
                               median=statistics.median(seconds) if seconds else None,
                               maximum=max(seconds) if seconds else None),
                  peak_working_set_bytes=max((r['peak_working_set_bytes'] for r in records), default=0),
                  toolchains=list({c.canonical(r['binding']['toolchain']).decode():
                                   r['binding']['toolchain'] for r in records}.values()),
                  receipt_sha256={str(r['binding']['index']):
                                  c.digest(a.out/'rows'/f"{r['binding']['index']:04d}"/'receipt.json')
                                  for r in records})
    c.atomic(a.summary, c.canonical(result)+b'\n')
    print('VERIFIED RECEIPTS', len(records), 'OF 2400')


if __name__ == '__main__':
    main()
