"""Verify published signed center sources without importing binary objects."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from generate_center_block22 import canonical, render, require, sha
from run_center_blocks22 import roots
import base64

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    a = p.parse_args()
    root = a.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(policy['public_key'], validate=True))
    folder = root/'evidence/extensions/center-signed27/blocks'
    index = json.loads((sens/'center-signed27-index.json').read_text(encoding='utf-8'))
    require(index['schema'] == 1 and {p.name for p in folder.iterdir()} == set(index['blocks']), 'center index')
    for key, receipt_hash in index['blocks'].items():
        shard = int(key)
        require(0 <= shard < 48 and key == f'{shard:02d}', 'center index key')
        dest = folder/key
        require(not dest.is_symlink() and {p.name for p in dest.iterdir()} == {'receipt.json', 'lean.log'}, 'layout')
        raw = (dest/'receipt.json').read_bytes()
        require(sha(raw) == receipt_hash, 'receipt digest')
        signed = json.loads(raw)
        require(set(signed) == {'payload', 'signature'}, 'receipt shape')
        public.verify(base64.b64decode(signed['signature'], validate=True), canonical(signed['payload']))
        v = signed['payload']
        origin, b, result = v['origin_commit'], v['binding'], v['result']
        require(re.fullmatch('[0-9a-f]{40}', origin), 'origin')
        source = root/'evidence/extensions/affine-campaign/shards'/key
        affine = json.loads((source/'receipt.json').read_text(encoding='utf-8'))
        public.verify(base64.b64decode(affine['signature'], validate=True), canonical(affine['payload']))
        raw_affine = (source/f'Affine{shard*50:04d}.lean').read_bytes()
        generated = render(shard, raw_affine.decode('utf-8').replace('\r\n', '\n')).encode()
        require(b['shard'] == shard and b['input_receipt_sha256'] == sha((source/'receipt.json').read_bytes()) and
            b['input_source_sha256'] == sha(raw_affine) == affine['payload']['binding']['source_sha256'] and
            b['source_sha256'] == sha(generated) == result['source_sha256'] and
            b['identity']['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
            b['identity']['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
            b['identity']['signer'] == 'policy' and
            b['identity']['runner_sha256'] == sha((sens/'run_center_blocks22.py').read_bytes()) and
            b['identity']['generator_sha256'] == sha((sens/'generate_center_block22.py').read_bytes()) and
            result['status'] == 'accepted' and result['exit_code'] == 0 and
            result['log_sha256'] == sha((dest/'lean.log').read_bytes()), 'source binding')
        log = (dest/'lean.log').read_text(encoding='utf-8').replace('\r\n', '\n')
        verdict = roots(log, 55)
        expected = {f'FloquetAffineBlock{shard*50:04d}.checked_{k:04d}' for k in range(shard*50, shard*50+50)}
        expected |= {f'FloquetReturnData.Block{shard*50:04d}.'+n for n in
                     ('checks', 'center_checks', 'center_rel', 'inside', 'lengths')}
        require(set(verdict) == expected and verdict == result['roots'], 'kernel verdicts')
    print('VERIFIED_SIGNED_CENTER_SOURCES', len(index['blocks']), 'blocks')

if __name__ == '__main__':
    main()
