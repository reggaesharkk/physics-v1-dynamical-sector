"""Generate exact affine bookkeeping obligations bound to signed V47 roots."""
import argparse
import base64
import json
from pathlib import Path
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from affine_data import canonical, check_roots, matrix, require, vector
from generate_tube_shards import POLICY_SHA, digest


def literal(v):
    if isinstance(v, (tuple, list)):
        if len(v) == 2 and all(type(x) is int for x in v):
            return f'({v[0]}, {v[1]})'
        return '['+', '.join(map(literal, v))+']'
    raise ValueError('invalid literal')


def main():
    p = argparse.ArgumentParser()
    for n in ('project', 'rows', 'policy', 'out', 'checkpoint'):
        p.add_argument('--'+n, type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--size', type=int, default=50)
    a = p.parse_args()
    require(0 <= a.start < a.stop <= 2400 and a.size == 50 and a.start % 50 == 0 and
            a.stop % 50 == 0, 'range')
    require(digest(a.policy.read_bytes()) == POLICY_SHA, 'policy binding')
    policy = json.loads(a.policy.read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy['public_key'], validate=True))
    sys.path.insert(0, str(a.project.resolve()))
    from generate import Dataset
    ds = Dataset(a.checkpoint)
    try:
        data = ds.data
        require(data['bits'] == 192 and data['nominal_steps'] == 2400, 'configuration')
        radius = data['radius'][1]
        require(type(radius) is int and radius >= 0, 'radius')
        a.out.mkdir(parents=True, exist_ok=False)
        manifest = {}
        for start in range(a.start, a.stop, a.size):
            lines = ['import AffineInteger', 'set_option maxRecDepth 1000',
                     'set_option maxHeartbeats 20000000', 'namespace FloquetAffineRows',
                     f'def radius : Int := {radius}',
                     'def B : FloquetV45.Vec := [FloquetV45.sym radius, FloquetV45.q 0, '
                     'FloquetV45.sym radius]']
            for k in range(start, start+a.size):
                path = a.rows/f'{k:04d}'
                raw = (path/f'Row{k:04d}.lean').read_bytes()
                receipt_raw = (path/'receipt.json').read_bytes()
                receipt = json.loads(receipt_raw)
                require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
                payload = receipt['payload']
                public.verify(base64.b64decode(receipt['signature'], validate=True), canonical(payload))
                require(payload['status'] == 'accepted' and payload['exit_code'] == 0 and
                        payload['binding']['index'] == k and
                        payload['binding']['source_sha256'] == digest(raw), 'root binding')
                check_roots(data, k, raw.decode('utf-8'))
                row = data['records'][k]
                require(row['k'] == k, 'index')
                if k < 2399:
                    nxt = data['records'][k+1]
                    require(all(row['next_'+n] == nxt[n] for n in ('center', 'W', 'dx')),
                            'discontinuous next row')
                s = f'{k:04d}'
                fields = (('C', 'center', 'Vec', vector), ('W', 'W', 'Mat', matrix),
                          ('D', 'dx', 'Vec', vector), ('X', 'X', 'Vec', vector),
                          ('U', 'U', 'Mat', matrix), ('E', 'end', 'Vec', vector),
                          ('NC', 'next_center', 'Vec', vector), ('NW', 'next_W', 'Mat', matrix),
                          ('ND', 'next_dx', 'Vec', vector))
                vals = {}
                for name, field, typ, shape in fields:
                    value = shape(row[field])
                    vals[name] = value
                    lines.append(f'def {name}_{s} : FloquetV45.{typ} := {literal(value)}')
                names = ' '.join(f'{n}_{s}' for n, _, _, _ in fields)
                lines.append(f'theorem checked_{s} : FloquetAffine.check B {names} := by decide +kernel')
                lines.append(f'#print axioms checked_{s}')
                manifest[s] = dict(source_sha256=digest(raw), receipt_sha256=digest(receipt_raw),
                    literals_sha256=digest(canonical(dict(radius=radius, fields=vals))))
            lines.append('end FloquetAffineRows')
            (a.out/f'Affine{start:04d}.lean').write_text('\n'.join(lines)+'\n', encoding='utf-8', newline='\n')
        (a.out/'input-bindings.json').write_bytes(canonical(manifest)+b'\n')
        print('GENERATED', len(manifest), 'affine checks')
    finally:
        ds.close()


if __name__ == '__main__':
    main()
