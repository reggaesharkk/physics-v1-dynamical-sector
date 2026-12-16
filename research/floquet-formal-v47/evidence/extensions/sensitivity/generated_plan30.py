"""Recompute a compact source plan from all signed integer roots without running Lean."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_real_batch30 import render as batch_source
from run_center_blocks22 import LEAN, MATHLIB, digest
from split_source14 import render as split_source, roots as step_roots

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--write', action='store_true')
    a = p.parse_args()
    root = a.research.resolve()
    sys.path.insert(0, str(root))
    import campaign as c
    from shared import statement
    sens = root/'evidence/extensions/sensitivity'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    helpers = ('generate_real_batch30.py', 'split_source14.py', 'generate_neutral_row.py',
               'generate_closure_row.py', 'generate_step_bindings.py')
    records, batches, shards = [], [], []
    for k in range(2400):
        folder = root/'evidence/rows'/f'{k:04d}'
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v, raw = doc['payload'], (folder/f'Row{k:04d}.lean').read_bytes()
        b = v['binding']
        text = raw.decode('utf-8').replace('\r\n', '\n')
        require(v['status'] == 'accepted' and v['exit_code'] == 0 and b['index'] == k and b['toolchain']['git'] == LEAN and
                b['checkpoint_sha256'] == c.CHECKPOINT and b['source_sha256'] == sha(raw) and
                b['statement_sha256'] == sha(statement(text, k).encode()) and v['log_sha256'] == digest(folder/'lean.log') and
                v['axioms'] == c.axiom_check((folder/'lean.log').read_text(encoding='utf-8'), step_roots(k)[0]) and
                not c.FORBIDDEN.search(text), 'integer receipt '+str(k))
        split, original = split_source(k, text, sens)
        require(not c.FORBIDDEN.search(split), 'forbidden generated source '+str(k))
        records.append([k, digest(folder/'receipt.json'), sha(raw), b['statement_sha256'],
                        sha(split.encode()), sha(original.encode())])
        if k % 5 == 0:
            batches.append([k, sha(batch_source(k).encode())])
        if k % 50 == 49:
            shards.append(dict(first=k-49, count=50, rows_sha256=sha(canonical(records)),
                               batches_sha256=sha(canonical(batches))))
            records, batches = [], []
    manifest = dict(schema=1, rows=2400, batches=480, lean_git=LEAN, mathlib_git=MATHLIB,
                    checkpoint_sha256=c.CHECKPOINT, helpers_sha256={n:digest(sens/n) for n in helpers}, shards=shards)
    if a.write:
        with a.manifest.open('xb') as f:
            f.write(canonical(manifest)+b'\n')
    else:
        require(json.loads(a.manifest.read_text(encoding='utf-8')) == manifest, 'source plan mismatch')
    print('VERIFIED_SOURCE_PLAN', len(shards), 'shards', sha(canonical(manifest)))

if __name__ == '__main__':
    main()
