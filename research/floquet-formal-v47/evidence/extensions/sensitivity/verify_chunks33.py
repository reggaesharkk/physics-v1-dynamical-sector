"""Independently check combined chunk receipts, sources and stored objects."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_chunk33 import WIDTH, render
from run_center_blocks22 import LEAN, MATHLIB, digest, roots
from compact_olean import unpack

def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'center-build', 'out'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--start', type=int, required=True)
    p.add_argument('--stop', type=int, required=True)
    p.add_argument('--local-signer', action='store_true')
    a = p.parse_args()
    root, center, out = (x.resolve() for x in (a.research, a.center_build, a.out))
    require(0 <= a.start < a.stop <= 2400 and a.start % WIDTH == a.stop % WIDTH == 0 and
            subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit, 'range or commit')
    sys.path.insert(0, str(root))
    import campaign as c
    import build_analytic7 as planner
    from shared import statement
    sens = root/'evidence/extensions/sensitivity'
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    signer = Ed25519PublicKey.from_public_bytes(c.un64((out/'local-public-key.json').read_text().strip())) if a.local_signer else policy
    center_key = (Ed25519PublicKey.from_public_bytes(c.un64((center/'local-public-key.json').read_text().strip()))
                  if (center/'local-public-key.json').exists() else policy)

    def signed(path, key):
        require(path.is_file() and not path.is_symlink(), 'receipt path')
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        key.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0 and
            v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0, 'receipt origin or verdict')
        return v['binding'], v['result']

    require({x.name for x in (out/'chunks').iterdir()} == {f'{k:04d}' for k in range(a.start, a.stop, WIDTH)},
            'extra or missing chunks')
    paths = [center/'base-objects']+[x for x in (center/'dependencies').iterdir() if x.is_dir()]
    known = {p.stem:p for d in paths for p in d.glob('*.olean')}
    planner.TARGETS = ('CanonicalWallFlow', 'WallVariationExistence', 'WallTubeExistence', 'StepBinding', 'InflatedInteger')
    plan = planner.plan(root, a.commit)
    prior, identity = [], None
    for name, src, _ in plan:
        if name in known:
            h = digest(known[name])
        else:
            folder = out/'support'/name
            b, r = signed(folder/'receipt.json', signer)
            require(b['module'] == name and b['source_sha256'] == digest(src) and
                    b['prior_objects_sha256'] == sha(canonical(prior)) and digest(folder/(name+'.lean')) == digest(src) and
                    digest(folder/(name+'.olean')) == r['olean_sha256'] and digest(folder/'lean.log') == r['log_sha256'] and
                    roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'),
                          src.read_bytes().count(b'#print axioms ')) == r['roots'], 'support '+name)
            if identity is None:
                identity = b['identity']
            require(b['identity'] == identity, 'mixed support identities')
            h = r['olean_sha256']
        prior.append((name, h))
    require(identity and identity['lean']['git'] == LEAN and identity['mathlib'] == MATHLIB and
            identity['runner_sha256'] == digest(sens/'run_chunks33.py') and
            identity['generator_sha256'] == digest(sens/'generate_chunk33.py') and
            identity['representation'] == 'combined-two' and
            identity['signer_public_sha256'] == sha(signer.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)) and
            identity['support_plan_sha256'] == sha(canonical([(n, digest(src)) for n,src,_ in plan])), 'runner identity')
    for name, h in identity['helpers_sha256'].items():
        path = root/name if name in ('campaign.py', 'shared.py') else sens/name
        require(path.name == name and digest(path) == h, 'helper '+name)
    for first in range(a.start, a.stop, WIDTH):
        folder = out/'chunks'/f'{first:04d}'
        b, r = signed(folder/'receipt.json', signer)
        require(b['identity'] == identity and b['first'] == first and b['support_objects_sha256'] == sha(canonical(prior)), 'chunk binding')
        cf = center/'blocks'/f'{first//50:02d}'
        cb, cr = signed(cf/'receipt.json', center_key)
        require(cb['shard'] == first//50 and b['center_receipt_sha256'] == digest(cf/'receipt.json') and
                b['center_olean_sha256'] == cr['olean_sha256'], 'center binding')
        rows, inputs = [], []
        for k in range(first, first+WIDTH):
            d = root/'evidence/rows'/f'{k:04d}'
            doc = json.loads((d/'receipt.json').read_text(encoding='utf-8'))
            policy.verify(c.un64(doc['signature']), canonical(doc['payload']))
            v, raw = doc['payload'], (d/f'Row{k:04d}.lean').read_bytes()
            rb = v['binding']
            require(v['status'] == 'accepted' and v['exit_code'] == 0 and rb['index'] == k and
                    rb['toolchain']['git'] == LEAN and rb['checkpoint_sha256'] == c.CHECKPOINT and
                    rb['source_sha256'] == sha(raw) and v['log_sha256'] == digest(d/'lean.log') and
                    rb['statement_sha256'] == sha(statement(raw.decode().replace('\r\n', '\n'), k).encode()), 'integer input')
            rows.append(raw)
            inputs.append(dict(index=k, receipt_sha256=digest(d/'receipt.json'), source_sha256=sha(raw),
                               statement_sha256=rb['statement_sha256'], input_row_sha256=rb['input_row_sha256']))
        source, expected = render(first, rows, sens)
        name = f'Chunk{first:04d}'
        require(b['inputs'] == inputs and b['source_sha256'] == sha(source.encode()) == digest(folder/(name+'.lean')) and
                b['expected_roots_sha256'] == sha(canonical(expected)) and r['log_sha256'] == digest(folder/'lean.log') and
                roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == r['roots'] and
                set(r['roots']) == set(expected) and r['compressed_sha256'] == digest(folder/(name+'.olean.zlib')), 'chunk source or verdict')
        unpack(folder/(name+'.olean.zlib'), r['olean_sha256'], r['uncompressed_bytes'])
    print('VERIFIED_COMBINED_CHUNKS', (a.stop-a.start)//WIDTH, 'rows', a.stop-a.start)

if __name__ == '__main__':
    main()
