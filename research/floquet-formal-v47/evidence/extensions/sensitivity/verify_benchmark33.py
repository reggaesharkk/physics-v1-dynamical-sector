"""Verify the signed post-run benchmark attestation and exact generated source."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_chunk33 import render
from run_center_blocks22 import LEAN, MATHLIB, digest, roots

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    a = p.parse_args()
    root = a.research.resolve()
    require(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit, 'commit')
    sys.path.insert(0, str(root))
    import campaign as c
    from shared import statement
    sens, d = root/'evidence/extensions/sensitivity', root/'evidence/extensions/benchmark33'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    doc = json.loads((d/'attestation.json').read_text(encoding='utf-8'))
    public.verify(c.un64(doc['signature']), canonical(doc['payload']))
    v = doc['payload']
    require(v['kind'] == 'post_run_benchmark_attestation' and re.fullmatch('[0-9a-f]{40}', v['input_checkout']) and
            subprocess.run(['git', 'merge-base', '--is-ancestor', v['input_checkout'], a.commit], cwd=root).returncode == 0 and
            v['runner_sha256'] == digest(d/'benchmark_chunks33.py') and v['report_sha256'] == digest(d/'report.json') and
            v['source_sha256'] == digest(d/'Chunk0170.lean') and v['log_sha256'] == digest(d/'lean.log'), 'attestation')
    report = json.loads((d/'report.json').read_text(encoding='utf-8'))
    require(report['status'] == 'accepted' and report['exit_code'] == 0 and report['origin_commit'] == v['input_checkout'] and
            report['toolchain']['git'] == LEAN and report['mathlib'] == MATHLIB and
            report['source_sha256'] == v['source_sha256'] and report['log_sha256'] == v['log_sha256'] and
            report['generator_sha256'] == digest(sens/'generate_chunk33.py'), 'report identity')
    rows = []
    for k, item in zip(range(170, 172), report['inputs'], strict=True):
        folder = root/'evidence/rows'/f'{k:04d}'
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        rv, raw = doc['payload'], (folder/f'Row{k:04d}.lean').read_bytes()
        require(rv['status'] == 'accepted' and rv['binding']['index'] == k and rv['binding']['toolchain']['git'] == LEAN and
                rv['binding']['source_sha256'] == sha(raw) and rv['log_sha256'] == digest(folder/'lean.log') and
                rv['binding']['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()) and
                item == dict(index=k, receipt_sha256=digest(folder/'receipt.json'), source_sha256=sha(raw)), 'input')
        rows.append(raw)
    source, expected = render(170, rows, sens)
    require(sha(source.encode()) == v['source_sha256'] and roots((d/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'),
            len(expected)) == report['roots'] and set(report['roots']) == set(expected), 'source or kernel roots')
    center = root/'evidence/extensions/center-signed27/blocks/03/receipt.json'
    require(report['center_receipt_sha256'] == digest(center), 'center receipt')
    print('VERIFIED_BENCHMARK', len(rows), 'real steps', report['seconds'], report['peak_working_set_bytes'])

if __name__ == '__main__':
    main()
