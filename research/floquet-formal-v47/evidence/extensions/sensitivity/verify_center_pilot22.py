"""Check the published pilot's source, log, provenance and signed input."""
import argparse
import base64
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, render, require, sha
from run_center_blocks22 import roots

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    a = p.parse_args()
    root = a.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    provenance = json.loads((sens/'center22-provenance.json').read_text(encoding='utf-8'))
    require(provenance['scope'] == 'pilot 0 and generic center lemma', 'scope')
    for name, expected in provenance['files_sha256'].items():
        require('/' not in name and '\\' not in name and sha((sens/name).read_bytes()) == expected,
                'artifact '+name)
    folder = root/'evidence/extensions/affine-campaign/shards/00'
    signed = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root/'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    public.verify(base64.b64decode(signed['signature'], validate=True), canonical(signed['payload']))
    b = signed['payload']['binding']
    raw = (folder/'Affine0000.lean').read_bytes()
    require(signed['payload']['status'] == 'accepted' and signed['payload']['exit_code'] == 0 and
            b['shard'] == 0 and b['source_sha256'] == sha(raw) and
            signed['payload']['log_sha256'] == sha((folder/'lean.log').read_bytes()) and
            sha((folder/'receipt.json').read_bytes()) == provenance['input_receipt_sha256'], 'input binding')
    source = render(0, raw.decode('utf-8').replace('\r\n', '\n')).encode()
    require(source == (sens/'CenterBlock0000.lean').read_bytes(), 'generated source')
    for stem, count in (('PointCenters', 1), ('CenterBlock0000', 5)):
        report = json.loads((sens/(stem+'.json')).read_text(encoding='utf-8'))
        log = (sens/(stem+'.log')).read_bytes()
        verdicts = roots(log.decode('utf-8').replace('\r\n', '\n'), 55 if stem == 'CenterBlock0000' else count)
        if stem == 'CenterBlock0000':
            verdicts = {k:v for k,v in verdicts.items() if k.startswith('FloquetReturnData.Block0000.')}
        require(len(verdicts) == count and report['status'] == 'ok' and report['exit_code'] == 0 and
            report['source_sha256'] == sha((sens/(stem+'.lean')).read_bytes()) and
            report['log_sha256'] == sha(log) and
            report['mathlib_commit'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            report['toolchain']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            verdicts == report['verdicts'], 'verdict '+stem)
    print('VERIFIED_CENTER_PILOT 1 generic root, 5 block roots, 50 source rows')

if __name__ == '__main__':
    main()
