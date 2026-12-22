"""Generate small, source-bound integer certificates from signed V47 rows."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

FIELDS = ('X', 'center', 'tube', 'G', 'h')
SCALE = 2**192
POLICY_SHA = 'c43941ac2fab01595feeef74ac44343c5fbec6a54bdb57bacbf0f26fec904f5e'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def literals(source):
    result = {}
    for name in FIELDS:
        found = re.findall(r'(?m)^def ' + name + r' : (Vec|Iv) := (.+)$', source)
        require(len(found) == 1, 'missing or duplicate ' + name)
        typ, value = found[0]
        require(re.fullmatch(r'[\[\](), 0-9-]+', value) is not None, 'nonliteral ' + name)
        result[name] = (typ, value)
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rows', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--policy', type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--size', type=int, default=50)
    a = p.parse_args()
    require(0 <= a.start < a.stop <= 2400 and a.size > 0, 'range')
    require(digest(a.policy.read_bytes()) == POLICY_SHA, 'policy binding')
    policy = json.loads(a.policy.read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy['public_key'], validate=True))
    a.out.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for start in range(a.start, a.stop, a.size):
        lines = ['import TubeInteger', 'set_option maxRecDepth 1000',
                 'set_option maxHeartbeats 20000000', 'namespace FloquetTubeRows']
        for k in range(start, min(start+a.size, a.stop)):
            row = a.rows / f'{k:04d}'
            source_path = row / f'Row{k:04d}.lean'
            receipt_path = row / 'receipt.json'
            receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
            require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
            payload = receipt['payload']
            canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'),
                                   ensure_ascii=True).encode()
            public.verify(base64.b64decode(receipt['signature'], validate=True), canonical)
            require(payload['status'] == 'accepted' and payload['binding']['index'] == k,
                    'row status/index')
            raw = source_path.read_bytes()
            require(digest(raw) == payload['binding']['source_sha256'], 'source binding')
            values = literals(raw.decode('utf-8'))
            suffix = f'{k:04d}'
            for name in FIELDS:
                typ, value = values[name]
                lines.append(f'def {name}_{suffix} : FloquetV45.{typ} := {value}')
            lines.append(f'theorem checked_{suffix} : '
                         f'FloquetTube.marginCheck X_{suffix} tube_{suffix} G_{suffix} h_{suffix} ∧ '
                         f'FloquetTube.rangeCheck center_{suffix} ∧ '
                         f'FloquetTube.rangeCheck tube_{suffix} := by decide +kernel')
            lines.append(f"#print axioms checked_{suffix}")
            manifest[suffix] = dict(source_sha256=digest(raw),
                                    receipt_sha256=digest(receipt_path.read_bytes()),
                                    literals_sha256=digest(json.dumps(values, sort_keys=True,
                                        separators=(',', ':')).encode()))
        lines.append('end FloquetTubeRows')
        path = a.out / f'Tube{start:04d}.lean'
        path.write_text('\n'.join(lines)+'\n', encoding='utf-8', newline='\n')
    (a.out/'input-bindings.json').write_text(json.dumps(manifest, indent=2, sort_keys=True)+'\n',
                                           encoding='utf-8', newline='\n')
    print('GENERATED', len(manifest), 'tube checks')


if __name__ == '__main__':
    main()
