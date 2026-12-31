"""Verify the signed conditional assembly without trusting a log alone."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require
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
    sens = root/'evidence/extensions/sensitivity'
    evidence = root/'evidence/extensions/partial32'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    doc = json.loads((evidence/'receipt.json').read_text(encoding='utf-8'))
    require(set(doc) == {'payload', 'signature'}, 'receipt shape')
    public.verify(c.un64(doc['signature']), canonical(doc['payload']))
    v = doc['payload']
    b, r = v['binding'], v['result']
    require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
        ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0 and
        r['status'] == 'accepted' and r['exit_code'] == 0 and b['lean']['git'] == LEAN and b['mathlib'] == MATHLIB and
        b['runner_sha256'] == digest(sens/'run_partial32.py') and b['source_sha256'] == digest(sens/'ConcretePartial32.lean') and
        r['log_sha256'] == digest(evidence/'lean.log') and
        roots((evidence/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), 1) == r['roots'] and
        set(r['roots']) == {'FloquetConcreteLedger.concrete_if_remaining'}, 'partial verdict')
    require(b['ledger_receipt_sha256'] == digest(root/'evidence/extensions/ledger31/ledger/receipt.json') and
            b['batch_receipt_sha256'] == digest(root/'evidence/extensions/generated-pilot31/batches/0165/receipt.json'),
            'input receipts')
    source = (sens/'ConcretePartial32.lean').read_text(encoding='utf-8')
    require(not c.FORBIDDEN.search(source) and '¬ (b = 3 ∧ 15 ≤ i ∧ i < 20)' in source and
            'sectionPeriodicSimpleConclusion ((2400:ℝ)*nominalTime)' in source, 'theorem scope')
    print('VERIFIED_PARTIAL', '5 incorporated', '2395 remaining')

if __name__ == '__main__':
    main()
