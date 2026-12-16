"""Verify source-only signed pilot evidence against the frozen source plan."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_real_batch30 import render as batch_source
from run_center_blocks22 import LEAN, MATHLIB, digest, roots
from split_source14 import render as split_source, roots as step_roots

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
    from shared import statement
    sens = root/'evidence/extensions/sensitivity'
    evidence = root/'evidence/extensions/generated-pilot31'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))

    def signed(folder):
        doc = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0 and
            v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0 and
            v['result']['log_sha256'] == digest(folder/'lean.log'), 'receipt verdict')
        return v['binding'], v['result']

    def verdict(folder, result, source_hash, expected):
        require(result['source_sha256'] == source_hash and
                roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == result['roots'] and
                set(result['roots']) == set(expected) and re.fullmatch('[0-9a-f]{64}', result['olean_sha256']), 'kernel roots')

    batch, result = signed(evidence/'batches/0165')
    ident = batch['identity']
    require(ident['lean']['git'] == LEAN and ident['mathlib'] == MATHLIB and ident['signer'] == 'policy' and
            ident['runner_sha256'] == digest(sens/'run_generated_steps30.py') and
            ident['generator_sha256'] == digest(sens/'generate_real_batch30.py') and ident['rebuild_inputs'] is True and
            ident['planner_sha256'] == digest(sens/'build_analytic7.py') and batch['first'] == 165, 'runner identity')
    for name, h in ident['helpers_sha256'].items():
        path = (root/name) if name in ('campaign.py', 'shared.py') else (sens/name)
        require(path.name == name and digest(path) == h, 'helper '+name)
    center = root/'evidence/extensions/center-signed27/blocks/03'
    doc = json.loads((center/'receipt.json').read_text(encoding='utf-8'))
    public.verify(c.un64(doc['signature']), canonical(doc['payload']))
    require(batch['center_receipt_sha256'] == digest(center/'receipt.json') and
            batch['center_olean_sha256'] == doc['payload']['result']['olean_sha256'], 'center input')
    chain = json.loads((evidence/'support-chain.json').read_text(encoding='utf-8'))
    planner.TARGETS = ('CanonicalWallFlow', 'WallVariationExistence', 'WallTubeExistence', 'StepBinding', 'InflatedInteger')
    plan = planner.plan(root, a.commit)
    require([(x['module'], x['source_sha256']) for x in chain] == [(n, digest(src)) for n,src,_ in plan] and
            ident['support_plan_sha256'] == sha(canonical([(n, digest(src)) for n,src,_ in plan])), 'support plan')
    prior, checked = [], 0
    for entry, (name, src, _) in zip(chain, plan, strict=True):
        d = evidence/'support'/name
        if d.exists():
            b, r = signed(d)
            require(b['identity'] == ident and b['module'] == name and b['source_sha256'] == digest(src) and
                    b['prior_objects_sha256'] == sha(canonical(prior)) and r['olean_sha256'] == entry['olean_sha256'], 'support binding')
            require(roots((d/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'),
                          src.read_bytes().count(b'#print axioms ')) == r['roots'], 'support roots')
            checked += 1
        prior.append((name, entry['olean_sha256']))
    require(checked == 2 and batch['support_objects_sha256'] == sha(canonical(prior)) and len(batch['inputs']) == 5,
            'support chain or input count')
    for k, item in zip(range(165, 170), batch['inputs'], strict=True):
        row = root/'evidence/rows'/f'{k:04d}'
        doc = json.loads((row/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        rv, raw = doc['payload'], (row/f'Row{k:04d}.lean').read_bytes()
        text = raw.decode().replace('\r\n', '\n')
        require(rv['status'] == 'accepted' and rv['exit_code'] == 0 and rv['binding']['index'] == k and
                rv['binding']['source_sha256'] == sha(raw) and rv['log_sha256'] == digest(row/'lean.log') and
                rv['binding']['statement_sha256'] == sha(statement(text, k).encode()) and item['index'] == k and
                item['root_receipt_sha256'] == digest(row/'receipt.json') and item['root_source_sha256'] == sha(raw), 'root row')
        source, original = split_source(k, text, sens)
        require(item['source_sha256'] == sha(source.encode()), 'split source')
        previous = {}
        for name, data, expected in ((f'Row{k:04d}', raw, step_roots(k)[:1]),
                                     (f'NeutralSplit{k:04d}', source.encode(), step_roots(k))):
            d = evidence/'input-builds'/f'{k:04d}'/name
            b, r = signed(d)
            require(b['identity'] == ident and b['index'] == k and b['module'] == name and
                    b['root_receipt_sha256'] == digest(row/'receipt.json') and b['root_source_sha256'] == sha(raw) and
                    b['root_statement_sha256'] == rv['binding']['statement_sha256'] and
                    b['input_row_sha256'] == rv['binding']['input_row_sha256'] and b['checkpoint_sha256'] == c.CHECKPOINT and
                    b['original_source_sha256'] == sha(original.encode()) and b['source_sha256'] == sha(data) and
                    b['prior_inputs_sha256'] == sha(canonical(previous)) and
                    b['support_objects_sha256'] == batch['support_objects_sha256'], 'input binding')
            verdict(d, r, sha(data), expected)
            previous[name] = r['olean_sha256']
        require(previous == item['objects'], 'input object chain')
    expected = [f'FloquetConcreteBatch.B0165.certificate_{k:04d}' for k in range(165, 170)]
    require(batch['source_sha256'] == sha(batch_source(165).encode()), 'batch statement')
    verdict(evidence/'batches/0165', result, batch['source_sha256'], expected)
    print('VERIFIED_PUBLISHED_PILOT', 5, 'real-step roots', checked, 'support modules')

if __name__ == '__main__':
    main()
