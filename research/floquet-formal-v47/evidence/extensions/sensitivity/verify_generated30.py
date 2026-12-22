"""Check signed real-step evidence without trusting directory names or logs alone."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, require, sha
from generate_real_batch30 import render as batch_source
from run_center_blocks22 import LEAN, MATHLIB, digest, roots
from split_source14 import render as split_source, roots as step_roots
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
    root, center, out = (v.resolve() for v in (a.research, a.center_build, a.out))
    require(0 <= a.start < a.stop <= 2400 and a.start % 5 == a.stop % 5 == 0 and
            subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip() == a.commit,
            'range or commit')
    sys.path.insert(0, str(root))
    import campaign as c
    from shared import statement
    sens = root/'evidence/extensions/sensitivity'
    policy = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    signer = (Ed25519PublicKey.from_public_bytes(c.un64((out/'local-public-key.json').read_text().strip()))
              if a.local_signer else policy)
    center_key = (Ed25519PublicKey.from_public_bytes(c.un64((center/'local-public-key.json').read_text().strip()))
                  if (center/'local-public-key.json').exists() else policy)

    def signed(path, key):
        require(path.is_file() and not path.is_symlink(), 'receipt path')
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload', 'signature'}, 'receipt shape')
        key.verify(c.un64(doc['signature']), canonical(doc['payload']))
        v = doc['payload']
        require(re.fullmatch('[0-9a-f]{40}', v['origin_commit']) and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', v['origin_commit'], a.commit], cwd=root).returncode == 0,
            'receipt origin')
        require(v['result']['status'] == 'accepted' and v['result']['exit_code'] == 0, 'rejected result')
        return v['binding'], v['result']

    def artifact(folder, name, result, expected, source):
        require(result['source_sha256'] == sha(source) == digest(folder/(name+'.lean')) and
                result['log_sha256'] == digest(folder/'lean.log') and
                result['compressed_sha256'] == digest(folder/(name+'.olean.zlib')) and
                roots((folder/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n'), len(expected)) == result['roots'] and
                set(result['roots']) == set(expected), 'artifact '+name)
        unpack(folder/(name+'.olean.zlib'), result['olean_sha256'], result['uncompressed_bytes'])

    require({p.name for p in (out/'batches').iterdir()} == {f'{k:04d}' for k in range(a.start, a.stop, 5)} and
            {p.name for p in (out/'input-builds').iterdir()} == {f'{k:04d}' for k in range(a.start, a.stop)},
            'extra or missing indices')
    seen, identities = set(), set()
    for first in range(a.start, a.stop, 5):
        folder = out/'batches'/f'{first:04d}'
        b, result = signed(folder/'receipt.json', signer)
        ident = b['identity']
        require(ident['lean']['git'] == LEAN and ident['mathlib'] == MATHLIB and
                ident['signer'] == ('local' if a.local_signer else 'policy') and
                ident['signer_public_sha256'] == sha(signer.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)) and
                ident['runner_sha256'] == digest(sens/'run_generated_steps30.py') and
                ident['generator_sha256'] == digest(sens/'generate_real_batch30.py') and
                ident['planner_sha256'] == digest(sens/'build_analytic7.py') and ident['rebuild_inputs'] is True,
                'runner identity')
        identities.add(sha(canonical(ident)))
        require(b['first'] == first and len(b['inputs']) == 5, 'batch index')
        block = first//50
        cf = center/'blocks'/f'{block:02d}'
        cb, cr = signed(cf/'receipt.json', center_key)
        require(cb['shard'] == block and b['center_receipt_sha256'] == digest(cf/'receipt.json') and
                b['center_olean_sha256'] == cr['olean_sha256'], 'center binding')
        for k, item in zip(range(first, first+5), b['inputs'], strict=True):
            require(k not in seen and item['index'] == k, 'duplicate or missing index')
            seen.add(k)
            row = root/'evidence/rows'/f'{k:04d}'
            doc = json.loads((row/'receipt.json').read_text(encoding='utf-8'))
            policy.verify(c.un64(doc['signature']), canonical(doc['payload']))
            rv, raw = doc['payload'], (row/f'Row{k:04d}.lean').read_bytes()
            text = raw.decode().replace('\r\n', '\n')
            require(rv['status'] == 'accepted' and rv['exit_code'] == 0 and rv['binding']['index'] == k and
                    rv['binding']['toolchain']['git'] == LEAN and rv['binding']['checkpoint_sha256'] == c.CHECKPOINT and
                    rv['binding']['source_sha256'] == sha(raw) and rv['log_sha256'] == digest(row/'lean.log') and
                    rv['binding']['statement_sha256'] == sha(statement(text, k).encode()) and
                    rv['axioms'] == c.axiom_check((row/'lean.log').read_text(encoding='utf-8'), step_roots(k)[0]),
                    'integer root')
            source, original = split_source(k, text, sens)
            require(item['root_receipt_sha256'] == digest(row/'receipt.json') and
                    item['root_source_sha256'] == sha(raw) and item['source_sha256'] == sha(source.encode()), 'batch input')
            previous = {}
            for name, data, expected in ((f'Row{k:04d}', raw, step_roots(k)[:1]),
                                         (f'NeutralSplit{k:04d}', source.encode(), step_roots(k))):
                d = out/'input-builds'/f'{k:04d}'/name
                ib, ir = signed(d/'receipt.json', signer)
                require(ib['identity'] == ident and ib['index'] == k and ib['module'] == name and
                        ib['root_receipt_sha256'] == digest(row/'receipt.json') and ib['root_source_sha256'] == sha(raw) and
                        ib['root_statement_sha256'] == rv['binding']['statement_sha256'] and
                        ib['input_row_sha256'] == rv['binding']['input_row_sha256'] and
                        ib['checkpoint_sha256'] == c.CHECKPOINT and ib['original_source_sha256'] == sha(original.encode()) and
                        ib['support_objects_sha256'] == b['support_objects_sha256'] and
                        ib['prior_inputs_sha256'] == sha(canonical(previous)) and ib['source_sha256'] == sha(data),
                        'input receipt binding')
                artifact(d, name, ir, expected, data)
                previous[name] = ir['olean_sha256']
            require(item['objects'] == previous, 'input objects')
        expected = [f'FloquetConcreteBatch.B{first:04d}.certificate_{k:04d}' for k in range(first, first+5)]
        artifact(folder, f'RealBind{first:04d}', result, expected, batch_source(first).encode())
        require(b['source_sha256'] == sha(batch_source(first).encode()), 'batch statement')
    require(len(identities) == 1 and len(seen) == a.stop-a.start, 'mixed identities or incomplete range')
    print('VERIFIED_GENERATED_STEPS', len(seen), 'indices', a.start, a.stop)

if __name__ == '__main__':
    main()
