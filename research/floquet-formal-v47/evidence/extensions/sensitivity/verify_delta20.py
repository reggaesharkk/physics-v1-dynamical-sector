"""Verify the signed, source-only V47 evidence delta without running Lean.

An optional private checkpoint also checks each integer row against its input.
"""
import argparse
import json
from pathlib import Path
import re
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    p.add_argument('--checkpoint', type=Path)
    a = p.parse_args()
    root = a.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(sens))
    import campaign as c
    from generate_neutral_row import render
    from shared import statement

    index = json.loads((root/'evidence/snapshots/campaign20-index.json').read_text(encoding='utf-8'))
    require(index['schema'] == 1, 'index schema')
    snapshot_path = sens/'campaign19-snapshot.json'
    require(c.digest(snapshot_path) == index['selection_sha256'], 'snapshot hash')
    snapshot = json.loads(snapshot_path.read_text(encoding='utf-8'))
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    ds = c.Dataset(a.checkpoint) if a.checkpoint else None

    def signed(folder, source, digest):
        require(not folder.is_symlink() and all(not p.is_symlink() for p in folder.iterdir()), 'symlink')
        path = folder/'receipt.json'
        require(c.digest(path) == digest, 'receipt hash')
        receipt = json.loads(path.read_text(encoding='utf-8'))
        require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
        payload = receipt['payload']
        public.verify(c.un64(receipt['signature']), c.canonical(payload))
        require(payload['status'] == 'accepted' and payload['exit_code'] == 0 and
                payload['binding']['toolchain']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
                payload['binding']['source_sha256'] == c.digest(folder/source) and
                payload['log_sha256'] == c.digest(folder/'lean.log'), 'signed binding')
        return payload, payload['binding'], (folder/'lean.log').read_text(encoding='utf-8')

    try:
        for key, item in snapshot['roots'].items():
            require(c.digest(root/'evidence/rows'/f'{int(key):04d}'/'receipt.json') == item['receipt_sha256'],
                    'missing snapshot root '+key)
        for kind, entries in snapshot['shards'].items():
            for key, item in entries.items():
                path = root/'evidence/extensions'/(kind+'-campaign')/'shards'/f'{int(key):02d}'/'receipt.json'
                require(c.digest(path) == item['receipt_sha256'], 'missing snapshot shard '+key)
        for key, digest in index['roots'].items():
            k = int(key)
            require(0 <= k < 2400 and str(k) == key, 'root index')
            folder = root/'evidence/rows'/f'{k:04d}'
            name = f'Row{k:04d}.lean'
            v, b, log = signed(folder, name, digest)
            text = (folder/name).read_text(encoding='utf-8')
            require(b['index'] == k and not c.FORBIDDEN.search(text) and
                    b['statement_sha256'] == c.sha(statement(text, k).encode()) and
                    v['axioms'] == c.axiom_check(log, f'FloquetV45.Row{k:04d}.pilot_{k}_pass'), 'root statement')
            for name, h in b['files_sha256'].items():
                require(c.digest(root/name) == h, 'root generator '+name)
            if ds:
                c.verify_record(folder, ds, k, b['toolchain'], public)

        types = dict(tube=('Step', 'FloquetStepRows', 'steps', 'step_campaign.py'),
                     inflated=('Inflated', 'FloquetInflatedRows', 'inflated', 'inflated_campaign.py'),
                     affine=('Affine', 'FloquetAffineRows', 'affine', 'affine_campaign.py'))
        for kind, entries in index['shards'].items():
            prefix, namespace, sources, script = types[kind]
            for key, digest in entries.items():
                shard = int(key)
                require(0 <= shard < 48 and str(shard) == key, 'shard index')
                folder = root/'evidence/extensions'/(kind+'-campaign')/'shards'/f'{shard:02d}'
                name = f'{prefix}{shard*50:04d}.lean'
                v, b, log = signed(folder, name, digest)
                text = (folder/name).read_text(encoding='utf-8')
                indices = [f'{k:04d}' for k in range(shard*50, shard*50+50)]
                statements = re.findall(r'(?m)^theorem checked_(\d{4}) : (.+) := by decide \+kernel$', text)
                inputs = json.loads((folder/'inputs.json').read_text(encoding='utf-8'))
                require(b['shard'] == shard and b['indices'] == indices and set(inputs) == set(indices) and
                        [k for k, _ in statements] == indices and not c.FORBIDDEN.search(text) and
                        b['statements_sha256'] == c.sha(c.canonical(statements)) and
                        b['inputs_sha256'] == c.sha(c.canonical(inputs)) and
                        v['axioms'] == [c.axiom_check(log, namespace+'.checked_'+k) for k in indices], 'shard statement')
                for n, h in b['files_sha256'].items():
                    path = root/n[8:] if n.startswith('project/') else (
                        root/'evidence/extensions'/sources/n[6:] if n.startswith('steps/') else
                        root/'evidence/extensions'/(kind+'-campaign')/n)
                    require(c.digest(path) == h, 'shard generator '+n)
                for k in indices:
                    row = root/'evidence/rows'/k
                    rb = json.loads((row/'receipt.json').read_text(encoding='utf-8'))['payload']['binding']
                    require(inputs[k]['receipt_sha256'] == c.digest(row/'receipt.json') and
                            inputs[k]['source_sha256'] == c.digest(row/f'Row{k}.lean') and
                            inputs[k]['input_row_sha256'] == rb['input_row_sha256'], 'shard root '+k)

        deps = root/'evidence/extensions/neutral-olean-samples/dependencies-existing-local.json'
        for key, entry in index['real'].items():
            k = int(key)
            require(0 <= k < 2400 and str(k) == key and entry['kind'] in ('legacy', 'compact'), 'real index')
            folder = root/'evidence/extensions/neutral-verified-sources/rows'/f'{k:04d}'
            name = f'Neutral{k:04d}.lean'
            v, b, log = signed(folder, name, entry['receipt_sha256'])
            row = root/'evidence/rows'/f'{k:04d}'
            rb = json.loads((row/'receipt.json').read_text(encoding='utf-8'))['payload']['binding']
            text = (folder/name).read_text(encoding='utf-8')
            statement_hash = c.sha(b'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime')
            require(b['index'] == k and b['domain'] == 'floquet-real-step-'+
                    ('compact' if entry['kind'] == 'compact' else 'olean')+'-v1' and
                    b['root_receipt_sha256'] == c.digest(row/'receipt.json') and
                    b['input_row_sha256'] == rb['input_row_sha256'] and b['dependencies_sha256'] == c.digest(deps) and
                    b['statement_sha256'] == statement_hash and not c.FORBIDDEN.search(text) and
                    text == render(k, (row/f'Row{k:04d}.lean').read_text(encoding='utf-8'), sens), 'real statement')
            for n, h in b['files_sha256'].items():
                require(c.digest(sens/n) == h, 'real generator '+n)
            expected = [f'FloquetV45.Row{k:04d}.pilot_{k}_pass', f'FloquetStepRows.checked_{k:04d}',
                        f'FloquetInflatedRows.checked_{k:04d}'] + [f'FloquetBound.Row{k:04d}.'+n for n in
                        ('variation', 'flow_variation', 'canonical_center_certificate',
                         'canonical_neutral_flow_step_certificate', 'certified_step')]
            require(v['axioms'] == {n: c.axiom_check(log, n) for n in expected}, 'real axioms')
        print('VERIFIED_DELTA20', len(index['roots']), 'roots',
              {k: len(v) for k, v in index['shards'].items()}, len(index['real']), 'real sources')
    finally:
        if ds:
            ds.close()


if __name__ == '__main__':
    main()
