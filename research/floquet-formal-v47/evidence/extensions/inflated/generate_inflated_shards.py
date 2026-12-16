"""Generate one-tick neighborhood margin obligations from signed roots."""
import argparse
import base64
import json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_tube_shards import digest, literals, require, POLICY_SHA


def main():
    p = argparse.ArgumentParser()
    for name in ('rows', 'policy', 'out'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--size', type=int, default=50)
    a = p.parse_args()
    require(0 <= a.start < a.stop <= 2400 and a.size > 0, 'range')
    require(digest(a.policy.read_bytes()) == POLICY_SHA, 'policy')
    policy = json.loads(a.policy.read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy['public_key'], validate=True))
    a.out.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for start in range(a.start, a.stop, a.size):
        lines = ['import InflatedInteger', 'set_option maxRecDepth 1000',
                 'set_option maxHeartbeats 20000000', 'namespace FloquetInflatedRows']
        for k in range(start, min(start+a.size, a.stop)):
            row = a.rows/f'{k:04d}'
            raw = (row/f'Row{k:04d}.lean').read_bytes()
            receipt_raw = (row/'receipt.json').read_bytes()
            receipt = json.loads(receipt_raw)
            require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
            payload = receipt['payload']
            canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
            public.verify(base64.b64decode(receipt['signature'], validate=True), canonical)
            require(payload['status'] == 'accepted' and payload['exit_code'] == 0 and
                    payload['binding']['index'] == k and digest(raw) == payload['binding']['source_sha256'],
                    'source binding')
            values = literals(raw.decode('utf-8'))
            suffix = f'{k:04d}'
            for name in ('X', 'tube', 'G', 'h'):
                typ, value = values[name]
                lines.append(f'def {name}_{suffix} : FloquetV45.{typ} := {value}')
            lines.append(f'theorem checked_{suffix} : FloquetTube.marginCheck '
                         f'(FloquetTube.inflate X_{suffix}) tube_{suffix} G_{suffix} h_{suffix} '
                         ':= by decide +kernel')
            lines.append(f'#print axioms checked_{suffix}')
            manifest[suffix] = dict(source_sha256=digest(raw), receipt_sha256=digest(receipt_raw),
                literals_sha256=digest(json.dumps(values, sort_keys=True, separators=(',', ':')).encode()))
        lines.append('end FloquetInflatedRows')
        (a.out/f'Inflated{start:04d}.lean').write_text('\n'.join(lines)+'\n', encoding='utf-8', newline='\n')
    (a.out/'input-bindings.json').write_text(json.dumps(manifest, indent=2, sort_keys=True)+'\n',
                                            encoding='utf-8', newline='\n')
    print('GENERATED', len(manifest), 'inflated checks')


if __name__ == '__main__':
    main()
