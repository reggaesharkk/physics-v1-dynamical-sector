"""Exercise real timeout and memory receipts with a disposable signing key."""
import argparse
import json
from pathlib import Path
import tempfile

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
import campaign as c


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--probe-out', type=Path, required=True)
    p.add_argument('--lean', default='lean')
    a = p.parse_args()
    exe, tc = c.toolchain(a.lean)
    policy = json.loads((c.ROOT/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    ds = c.Dataset(a.checkpoint)
    try:
        row = a.out/'rows'/'0000'
        c.verify_record(row, ds, 0, tc, public)
        source = (row/'Row0000.lean').read_text(encoding='utf-8')
        a.probe_out.mkdir(parents=True, exist_ok=False)
        key = Ed25519PrivateKey.generate()
        pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        c.atomic(a.probe_out/'public-key.txt', c.b64(pub).encode()+b'\n')
        with tempfile.TemporaryDirectory(prefix='floquet-probe-') as tmp:
            build = Path(tmp)
            c.atomic(build/'FloquetCore.lean', (c.ROOT/'FloquetCore.lean').read_bytes())
            result = c.execute(exe, 'FloquetCore.lean', build, a.probe_out/'core.log',
                               240, 1600, 'FloquetCore.olean')
            c.require(result['status'] == 'ok', 'core build')
            core_hash = c.digest(build/'FloquetCore.olean')
            for name, timeout, memory in [('timeout', 0.01, 1600), ('memory_limit', 240, 1)]:
                out = a.probe_out/name
                accepted = c.run_one(0, source, ds, tc, key, build, out, exe, timeout, memory, core_hash)
                c.require(not accepted, 'probe unexpectedly accepted')
                failure = next((out/'failures'/'0000').glob('*/failure.json'))
                record = json.loads(failure.read_text(encoding='utf-8'))
                key.public_key().verify(c.un64(record['signature']), c.canonical(record['payload']))
                c.require(record['payload']['status'] == name, 'unexpected failure classification')
        print('REAL LIMIT PROBES PASSED')
    finally:
        ds.close()


if __name__ == '__main__':
    main()
