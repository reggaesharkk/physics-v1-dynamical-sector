"""Check the signed source-only production pilot without importing Lean objects."""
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
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    require(git('rev-parse', 'HEAD') == a.commit, 'commit')
    sys.path[:0] = [str(root)]
    import campaign as c
    import build_analytic7 as planner
    from shared import statement
    sens = root/'evidence/extensions/sensitivity'
    d = root/'evidence/extensions/chunk-pilot35'
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))

    def signed(path):
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'shape')
        public.verify(c.un64(doc['signature']), canonical(doc['payload']))
        return doc['payload']

    v = signed(d/'receipt.json')
    require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
        ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0, 'origin')
    b, r = v['binding'], v['result']
    ident = b['identity']
    require(b['first'] == 172 and r['status'] == 'accepted' and r['exit_code'] == 0 and
        ident['lean']['git'] == LEAN and ident['mathlib'] == MATHLIB and ident['signer'] == 'policy' and
        ident['runner_sha256'] == digest(sens/'run_chunks33.py') and
        ident['generator_sha256'] == digest(sens/'generate_chunk33.py') and
        ident['planner_sha256'] == digest(sens/'build_analytic7.py'), 'identity')
    for name, h in ident['helpers_sha256'].items():
        path = root/name if name in ('campaign.py', 'shared.py') else sens/name
        require(path.name == name and digest(path) == h, 'helper '+name)
    planner.TARGETS = ('CanonicalWallFlow', 'WallVariationExistence', 'WallTubeExistence', 'StepBinding', 'InflatedInteger')
    plan = planner.plan(root, a.commit)
    require(ident['support_plan_sha256'] == sha(canonical([(n, digest(src)) for n,src,_ in plan])), 'support plan')
    chain = json.loads((d/'support-chain.json').read_text(encoding='utf-8'))
    require([x[0] for x in chain] == [n for n,_,_ in plan] and
        sha(canonical(chain)) == b['support_objects_sha256'], 'object chain')
    for i, (name, src, _) in enumerate(plan):
        folder = d/'support'/name
        if not folder.exists():
            continue
        sv = signed(folder/'receipt.json')
        sb, sr = sv['binding'], sv['result']
        require(sv['origin_commit'] == v['origin_commit'] and sb['identity'] == ident and sb['module'] == name and
            sb['source_sha256'] == digest(src) == digest(folder/(name+'.lean')) and
            sb['prior_objects_sha256'] == sha(canonical(chain[:i])) and
            sr['status'] == 'accepted' and sr['exit_code'] == 0 and sr['olean_sha256'] == chain[i][1] and
            sr['log_sha256'] == digest(folder/'lean.log') and
            roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'),
                  src.read_bytes().count(b'#print axioms ')) == sr['roots'], 'support '+name)
    rows, inputs = [], []
    for k in (172, 173):
        folder = root/'evidence/rows'/f'{k:04d}'
        rv = signed(folder/'receipt.json')
        rb, raw = rv['binding'], (folder/f'Row{k:04d}.lean').read_bytes()
        require(rv['status'] == 'accepted' and rv['exit_code'] == 0 and rb['index'] == k and
            rb['source_sha256'] == sha(raw) and rv['log_sha256'] == digest(folder/'lean.log') and
            rb['statement_sha256'] == sha(statement(raw.decode().replace('\r\n','\n'), k).encode()), 'input')
        rows.append(raw)
        inputs.append(dict(index=k, receipt_sha256=digest(folder/'receipt.json'), source_sha256=sha(raw),
            statement_sha256=rb['statement_sha256'], input_row_sha256=rb['input_row_sha256']))
    source, expected = render(172, rows, sens)
    require(b['inputs'] == inputs and b['source_sha256'] == sha(source.encode()) == digest(d/'Chunk0172.lean') and
        b['expected_roots_sha256'] == sha(canonical(expected)) and r['log_sha256'] == digest(d/'lean.log') and
        roots((d/'lean.log').read_text(encoding='utf-8').replace('\r\n','\n'), len(expected)) == r['roots'] and
        set(r['roots']) == set(expected) and
        b['center_receipt_sha256'] == digest(root/'evidence/extensions/center-signed27/blocks/03/receipt.json'),
        'pilot source or kernel verdict')
    print('VERIFIED_SIGNED_PRODUCTION_PILOT', '172..173', len(expected), 'roots', r['seconds'], r['peak_working_set_bytes'])


if __name__ == '__main__':
    main()
