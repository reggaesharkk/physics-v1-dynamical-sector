"""Verify the source-only signed continuation without compiled objects."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--evidence', type=Path)
    a = p.parse_args()
    root = a.research.resolve()
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    if git('rev-parse', 'HEAD') != a.commit:
        raise ValueError('checkout')
    sys.path[:0] = [str(root), str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    from generate_center_block22 import canonical, require, sha
    from generate_chunk33 import render
    from run_center_blocks22 import LEAN, MATHLIB, digest, roots
    from shared import statement
    d = a.evidence or root/'evidence/extensions/chunks-checked37'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    def signed(path):
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload','signature'}, 'shape')
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        return doc['payload']
    pilot = signed(root/'evidence/extensions/chunk-pilot35/receipt.json')
    ident = pilot['binding']['identity']
    require(ident['lean']['git'] == LEAN and ident['mathlib'] == MATHLIB and ident['signer'] == 'policy', 'toolchain')
    s = root/'evidence/extensions/sensitivity'
    require(ident['runner_sha256'] == digest(s/'run_chunks33.py') and
            ident['generator_sha256'] == digest(s/'generate_chunk33.py') and
            ident['planner_sha256'] == digest(s/'build_analytic7.py'), 'runner')
    for n, h in ident['helpers_sha256'].items():
        require(digest((root if n in ('campaign.py','shared.py') else s)/n) == h, 'helper '+n)
    require({p.name for p in (d/'chunks').iterdir()} == {'0162','0164','0174'}, 'chunk set')
    chain = json.loads((root/'evidence/extensions/chunk-pilot35/support-chain.json').read_text(encoding='utf-8'))
    for k in (162,164,174):
        f = d/'chunks'/f'{k:04d}'
        v = signed(f/'receipt.json')
        b, r = v['binding'], v['result']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git','merge-base','--is-ancestor',v['origin_commit'],a.commit], cwd=root).returncode == 0 and
            b['identity'] == ident and b['first'] == k and b['support_objects_sha256'] == sha(canonical(chain)) and
            r['status'] == 'accepted' and r['exit_code'] == 0, 'receipt '+str(k))
        rows, inputs = [], []
        for i in range(k,k+2):
            row = root/'evidence/rows'/f'{i:04d}'
            vrow = signed(row/'receipt.json')
            rb, raw = vrow['binding'], (row/f'Row{i:04d}.lean').read_bytes()
            require(vrow['status'] == 'accepted' and vrow['exit_code'] == 0 and rb['index'] == i and
                rb['source_sha256'] == sha(raw) and vrow['log_sha256'] == digest(row/'lean.log') and
                rb['statement_sha256'] == sha(statement(raw.decode().replace('\r\n','\n'), i).encode()), 'input')
            rows.append(raw)
            inputs.append(dict(index=i, receipt_sha256=digest(row/'receipt.json'), source_sha256=sha(raw),
                statement_sha256=rb['statement_sha256'], input_row_sha256=rb['input_row_sha256']))
        source, expected = render(k, rows, s)
        center = root/'evidence/extensions/center-signed27/blocks'/f'{k//50:02d}'/'receipt.json'
        require(b['inputs'] == inputs and b['source_sha256'] == sha(source.encode()) == digest(f/f'Chunk{k:04d}.lean') and
            b['expected_roots_sha256'] == sha(canonical(expected)) and b['center_receipt_sha256'] == digest(center) and
            r['log_sha256'] == digest(f/'lean.log') and
            roots((f/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'), len(expected)) == r['roots'] and
            set(r['roots']) == set(expected), 'source or verdict '+str(k))
        print('VERIFIED_SOURCE_ONLY_CHUNK', k, r['seconds'], r['peak_working_set_bytes'])


if __name__ == '__main__':
    main()
