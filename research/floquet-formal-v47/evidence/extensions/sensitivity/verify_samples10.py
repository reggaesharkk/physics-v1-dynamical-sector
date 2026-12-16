"""Verify the signed compact object sample and its exact input bindings."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from compact_olean import unpack

STATEMENT = 'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime'
FILES = ('AutonomousNeutral.lean', 'CanonicalCenter0000.lean', 'CanonicalNeutralStep0000.lean',
         'CanonicalStep0000.lean', 'CertifiedSteps.lean', 'build_analytic7.py',
         'checked_neutral_campaign.py', 'generate_closure_row.py', 'generate_neutral_row.py',
         'generate_step_bindings.py', 'neutral_campaign_olean.py', 'neutral_campaign_compact.py', 'compact_olean.py')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def un64(value):
    return base64.b64decode(value, validate=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    p.add_argument('--objects', type=Path, help='Optional compact rows directory')
    a = p.parse_args()
    root, tag = a.research.resolve(), '2399'
    sens = root/'evidence/extensions/sensitivity'
    sample = root/'evidence/extensions/neutral-compact-samples/rows'/tag
    integer = root/'evidence/rows'/tag
    deps = root/'evidence/extensions/neutral-olean-samples/dependencies-existing-local.json'
    key = Ed25519PublicKey.from_public_bytes(un64(json.loads((root/'policy.json').read_text())['public_key']))
    def signed(path):
        data = json.loads(path.read_text(encoding='utf-8'))
        require(set(data) == {'payload', 'signature'}, 'receipt shape')
        key.verify(un64(data['signature']), canonical(data['payload']))
        return data['payload']
    iv = signed(integer/'receipt.json')
    v = signed(sample/'receipt.json')
    b, ib = v['binding'], iv['binding']
    source, log = (sample/('Neutral'+tag+'.lean')).read_bytes(), (sample/'lean.log').read_bytes()
    require(iv['status'] == 'accepted' and iv['exit_code'] == 0 and ib['index'] == int(tag) and
            ib['source_sha256'] == sha((integer/('Row'+tag+'.lean')).read_bytes()) and
            iv['log_sha256'] == sha((integer/'lean.log').read_bytes()), 'integer binding')
    require(v['status'] == 'accepted' and v['exit_code'] == 0 and b['index'] == int(tag) and
            b['domain'] == 'floquet-real-step-compact-v1' and b['toolchain']['git'] ==
            'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and b['mathlib'] ==
            '56a005855ea17e0b0958f73ec801ae140b0a1679' and b['checkpoint_sha256'] ==
            'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018' and
            b['input_row_sha256'] == ib['input_row_sha256'] and
            b['root_receipt_sha256'] == sha((integer/'receipt.json').read_bytes()) and
            b['source_sha256'] == sha(source) and v['log_sha256'] == sha(log) and
            b['statement_sha256'] == sha(STATEMENT.encode()) and source.count(STATEMENT.encode()) == 1 and
            b['dependencies_sha256'] == sha(deps.read_bytes()) and
            b['files_sha256'] == {name: sha((sens/name).read_bytes()) for name in FILES} and
            v['storage_codec'] == 'zlib-6', 'compact binding')
    text = log.decode('utf-8')
    require('sorryAx' not in text and 'error:' not in text, 'kernel log')
    axioms = {}
    for name, values in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", text):
        vals = sorted(x.strip() for x in values.split(',') if x.strip())
        require(name not in axioms and set(vals) <= {'propext', 'Classical.choice', 'Quot.sound'}, 'axioms')
        axioms[name] = vals
    require(axioms == v['axioms'] and len(axioms) == 8, 'axiom verdict')
    if a.objects:
        obj = a.objects/tag/('Neutral'+tag+'.olean.zlib')
        require(sha(obj.read_bytes()) == v['compressed_sha256'], 'compressed hash')
        unpack(obj, v['olean_sha256'], v['uncompressed_bytes'])
    print('VERIFIED_COMPACT_SAMPLE', tag, flush=True)


if __name__ == '__main__':
    main()
