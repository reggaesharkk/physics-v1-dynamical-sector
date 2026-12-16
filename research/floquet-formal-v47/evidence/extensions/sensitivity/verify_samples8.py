"""Verify the published signed samples without requiring the private checkpoint."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
STATEMENT = 'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime'
LEAN = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'
MATHLIB = '56a005855ea17e0b0958f73ec801ae140b0a1679'
CHECKPOINT = 'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def un64(value):
    return base64.b64decode(value, validate=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--research', type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument('--objects', type=Path, help='Optional local rows directory with compiled objects')
    args = parser.parse_args()
    root = args.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    samples = root/'evidence/extensions/neutral-olean-samples'
    policy = json.loads((root/'policy.json').read_text(encoding='utf-8'))
    key = Ed25519PublicKey.from_public_bytes(un64(policy['public_key']))
    dep_path = samples/'dependencies-existing-local.json'
    dep = json.loads(dep_path.read_text(encoding='utf-8'))
    require(dep['lean_git'] == LEAN and dep['mathlib_git'] == MATHLIB and
            dep['source_commit'] == '869cf4734172be926683ec5678a98683d5712340', 'dependency identity')
    require(len({m['module'] for m in dep['modules']}) == len(dep['modules']) and
            all(re.fullmatch('[0-9a-f]{64}', m['olean_sha256']) and
                re.fullmatch('[0-9a-f]{64}', m['source_sha256']) for m in dep['modules']), 'dependency hashes')
    files = ('AutonomousNeutral.lean', 'CanonicalCenter0000.lean', 'CanonicalNeutralStep0000.lean',
             'CanonicalStep0000.lean', 'CertifiedSteps.lean', 'build_analytic7.py',
             'checked_neutral_campaign.py', 'generate_closure_row.py', 'generate_neutral_row.py',
             'generate_step_bindings.py', 'neutral_campaign_olean.py')
    expected_files = {name: sha((sens/name).read_bytes()) for name in files}
    for k in (0, 1, 2):
        tag = f'{k:04d}'
        folder = samples/'rows'/tag
        raw = (folder/'receipt.json').read_bytes()
        signed = json.loads(raw)
        require(set(signed) == {'payload', 'signature'}, 'receipt shape')
        key.verify(un64(signed['signature']), canonical(signed['payload']))
        v, b = signed['payload'], signed['payload']['binding']
        integer = root/'evidence/rows'/tag
        integer_raw = (integer/'receipt.json').read_bytes()
        integer_signed = json.loads(integer_raw)
        key.verify(un64(integer_signed['signature']), canonical(integer_signed['payload']))
        iv, ib = integer_signed['payload'], integer_signed['payload']['binding']
        require(iv['status'] == 'accepted' and iv['exit_code'] == 0 and ib['index'] == k and
                sha((integer/('Row'+tag+'.lean')).read_bytes()) == ib['source_sha256'] and
                sha((integer/'lean.log').read_bytes()) == iv['log_sha256'], 'integer binding '+tag)
        source = (folder/('Neutral'+tag+'.lean')).read_bytes()
        log = (folder/'lean.log').read_bytes()
        require(v['status'] == 'accepted' and v['exit_code'] == 0 and b['index'] == k and
                b['domain'] == 'floquet-real-step-olean-v1' and b['mathlib'] == MATHLIB and
                b['toolchain']['git'] == LEAN and b['checkpoint_sha256'] == CHECKPOINT and
                b['input_row_sha256'] == ib['input_row_sha256'] and b['root_receipt_sha256'] == sha(integer_raw) and
                b['source_sha256'] == sha(source) and v['log_sha256'] == sha(log) and
                b['statement_sha256'] == sha(STATEMENT.encode()) and source.count(STATEMENT.encode()) == 1 and
                b['dependencies_sha256'] == sha(dep_path.read_bytes()) and b['files_sha256'] == expected_files,
                'real binding '+tag)
        text = log.decode('utf-8')
        require('sorryAx' not in text and 'error:' not in text, 'log failure '+tag)
        verdicts = {}
        for name, axioms in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", text):
            values = sorted(v.strip() for v in axioms.split(',') if v.strip())
            require(name not in verdicts and set(values) <= ALLOWED, 'axioms '+tag)
            verdicts[name] = values
        require(verdicts == v['axioms'] and len(verdicts) == 8, 'verdict binding '+tag)
        if args.objects:
            require(sha((args.objects/tag/('Neutral'+tag+'.olean')).read_bytes()) == v['olean_sha256'],
                    'object binding '+tag)
        print('VERIFIED', tag, 'signature, source, log, inputs and statement', flush=True)


if __name__ == '__main__':
    main()
