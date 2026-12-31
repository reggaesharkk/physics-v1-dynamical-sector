"""Verify the published conditional ledger certificate and its signed chain."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_ledger28 import render
from run_center_blocks22 import LEAN, MATHLIB, digest, roots
from run_ledger31 import NAMES, support_roots

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    a = p.parse_args()
    root = a.research.resolve()
    require(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit, 'commit')
    sys.path.insert(0, str(root))
    import campaign as c
    import build_analytic7 as planner
    sens = root/'evidence/extensions/sensitivity'
    evidence = root/'evidence/extensions/ledger31'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    def signed(folder):
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0 and
            v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0, 'receipt origin or verdict')
        require(digest(folder/'lean.log') == v['result']['log_sha256'], 'kernel log')
        return v['binding'], v['result']
    ledger, result = signed(evidence/'ledger')
    ident = ledger['identity']
    require(ident['lean']['git'] == LEAN and ident['mathlib'] == MATHLIB and ident['signer'] == 'policy' and
            ident['runner_sha256'] == digest(sens/'run_ledger31.py') and
            ident['generator_sha256'] == digest(sens/'generate_ledger28.py') and
            all(digest(sens/n) == h for n,h in ident['helpers_sha256'].items()), 'ledger identity')
    require((sens/'ConcreteLedger28.lean').read_text(encoding='utf-8').replace('\r\n', '\n') == render() and
            ledger['source_sha256'] == digest(sens/'ConcreteLedger28.lean'), 'ledger source')
    require(roots((evidence/'ledger/lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(NAMES)) == result['roots'] and
            set(result['roots']) == {'FloquetConcreteLedger.'+n for n in NAMES}, 'ledger roots')
    require(len(ident['center_inputs']) == 48, 'center count')
    for k, item in enumerate(ident['center_inputs']):
        d = root/'evidence/extensions/center-signed27/blocks'/f'{k:02d}'
        doc = json.loads((d/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        require(item == dict(shard=k, receipt_sha256=digest(d/'receipt.json'),
                olean_sha256=doc['payload']['result']['olean_sha256']) and
                doc['payload']['binding']['shard'] == k and doc['payload']['result']['status'] == 'accepted', 'center binding')
    planner.TARGETS = ('ShardedSimplicity',)
    plan = planner.plan(root, a.commit)
    chain = json.loads((evidence/'build-chain.json').read_text(encoding='utf-8'))
    require([(x['module'], x['source_sha256']) for x in chain] == [(n, digest(src)) for n,src,_ in plan] and
            ident['plan_sha256'] == sha(canonical([(n, digest(src)) for n,src,_ in plan])), 'source plan')
    prior, checked = [], 0
    for entry, (name, src, _) in zip(chain, plan, strict=True):
        folder = evidence/'support'/name
        if folder.exists():
            binding, r = signed(folder)
            expected = support_roots(name, re.findall(r'(?m)^#print axioms ([A-Za-z0-9_\.]+)', src.read_text(encoding='utf-8')))
            require(binding['identity'] == ident and binding['module'] == name and binding['source_sha256'] == digest(src) and
                    binding['prior_sha256'] == sha(canonical(prior)) and r['olean_sha256'] == entry['olean_sha256'] and
                    roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == r['roots'] and
                    set(r['roots']) == set(expected), 'support '+name)
            checked += 1
        prior.append((name, entry['olean_sha256']))
    require(checked == 4 and ledger['prior_sha256'] == sha(canonical(prior)), 'ledger dependency chain')
    print('VERIFIED_CONCRETE_LEDGER', len(NAMES), 'roots', checked, 'support modules')

if __name__ == '__main__':
    main()
