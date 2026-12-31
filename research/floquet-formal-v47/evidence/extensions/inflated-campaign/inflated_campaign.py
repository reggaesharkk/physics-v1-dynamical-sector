"""Resumable, independently kernel-checked V47 neighborhood margin shards.

The caller supplies the private checkpoint and signing key locally. No arithmetic
replay is performed. A shard is reusable only after exact regeneration and
signature, source, statement, input, toolchain and log checks.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SIZE = 50
STEP_FILES = ('generate_inflated_shards.py', 'generate_tube_shards.py',
              'TubeInteger.lean', 'InflatedInteger.lean')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('run', 'verify'))
    for name in ('project', 'steps', 'rows', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--checkpoint', required=True)
    parser.add_argument('--key-file', type=Path)
    parser.add_argument('--lean', default='lean')
    parser.add_argument('--first', type=int, default=0, help='first shard number')
    parser.add_argument('--end', type=int, default=48, help='exclusive shard number')
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--timeout', type=float, default=240)
    parser.add_argument('--memory-mib', type=int, default=1600)
    a = parser.parse_args()
    require(0 <= a.first < a.end <= 48 and a.workers > 0 and
            a.timeout > 0 and a.memory_mib > 0, 'options')
    a.project, a.steps, a.rows, a.out = (p.resolve() for p in
                                        (a.project, a.steps, a.rows, a.out))
    sys.path.insert(0, str(a.project))
    import campaign as c
    from generate import Dataset

    policy = json.loads((a.project/'policy.json').read_text(encoding='utf-8'))
    public_bytes = c.un64(policy['public_key'])
    public = Ed25519PublicKey.from_public_bytes(public_bytes)
    exe, tc = c.toolchain(a.lean)
    files = {'project/' + n: c.digest(a.project/n) for n in c.FILES}
    files.update({'steps/' + n: c.digest(a.steps/n) for n in STEP_FILES})
    files['inflated_campaign.py'] = c.digest(Path(__file__).resolve())
    key = None
    if a.action == 'run':
        raw = (a.key_file.read_bytes() if a.key_file else
               c.un64(os.environ['FLOQUET_V47_SIGNING_KEY']))
        key = Ed25519PrivateKey.from_private_bytes(raw)
        require(key.public_key().public_bytes(serialization.Encoding.Raw,
                serialization.PublicFormat.Raw) == public_bytes, 'wrong signing key')

    ds = Dataset(a.checkpoint)
    try:
        # Verify existing signed roots and their precise statements and input hashes.
        row_inputs = {}
        for shard in range(a.first, a.end):
            for k in range(shard*SIZE, (shard+1)*SIZE):
                path = a.rows/f'{k:04d}'
                payload = c.verify_record(path, ds, k, tc, public)
                row_inputs[f'{k:04d}'] = dict(
                    input_row_sha256=payload['binding']['input_row_sha256'],
                    source_sha256=payload['binding']['source_sha256'],
                    statement_sha256=payload['binding']['statement_sha256'],
                    receipt_sha256=c.digest(path/'receipt.json'))
        base = a.out/'shards'
        if base.exists():
            for path in base.iterdir():
                require(path.is_dir() and not path.is_symlink() and
                        re.fullmatch(r'\d{2}', path.name) and int(path.name) < 48,
                        'unexpected shard directory')

        with tempfile.TemporaryDirectory(prefix='floquet-inflated-campaign-') as tmp:
            temp = Path(tmp)
            generated = temp/'generated'
            subprocess.run([sys.executable, str(a.steps/'generate_inflated_shards.py'),
                '--rows', str(a.rows), '--policy', str(a.project/'policy.json'),
                '--out', str(generated), '--start', str(a.first*SIZE), '--stop',
                str(a.end*SIZE), '--size', str(SIZE)], check=True)
            literals = json.loads((generated/'input-bindings.json').read_text(encoding='utf-8'))
            require(set(literals) == set(row_inputs), 'missing or duplicate generated indices')
            for k, binding in row_inputs.items():
                require(all(literals[k][n] == binding[n] for n in
                            ('source_sha256', 'receipt_sha256')), 'changed generated input ' + k)

            def shard_data(shard):
                start = shard*SIZE
                name = f'Inflated{start:04d}.lean'
                source = (generated/name).read_bytes()
                text = source.decode('utf-8')
                require(not c.FORBIDDEN.search(text), 'forbidden source')
                keys = [f'{k:04d}' for k in range(start, start+SIZE)]
                statements = re.findall(r'(?m)^theorem checked_(\d{4}) : (.+) := by decide \+kernel$', text)
                require([k for k, _ in statements] == keys, 'statement indices')
                inputs = {k: dict(row_inputs[k], literals_sha256=literals[k]['literals_sha256'])
                          for k in keys}
                binding = dict(shard=shard, indices=keys, toolchain=tc, files_sha256=files,
                    source_sha256=c.sha(source), inputs_sha256=c.sha(c.canonical(inputs)),
                    statements_sha256=c.sha(c.canonical(statements)))
                return name, source, inputs, binding

            def verify(shard, data):
                name, source, inputs, binding = data
                path = base/f'{shard:02d}'
                require(path.is_dir() and not path.is_symlink() and
                        all(not p.is_symlink() for p in path.iterdir()), 'shard symlink')
                require({p.name for p in path.iterdir()} ==
                        {name, 'inputs.json', 'lean.log', 'receipt.json'}, 'shard layout')
                require((path/name).read_bytes() == source, 'changed shard source')
                require((path/'inputs.json').read_bytes() == c.canonical(inputs)+b'\n', 'changed inputs')
                receipt = json.loads((path/'receipt.json').read_text(encoding='utf-8'))
                require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
                payload = receipt['payload']
                public.verify(c.un64(receipt['signature']), c.canonical(payload))
                require(payload['status'] == 'accepted' and payload['exit_code'] == 0 and
                        payload['binding'] == binding, 'receipt binding')
                require(payload['log_sha256'] == c.digest(path/'lean.log'), 'log hash')
                log = (path/'lean.log').read_text(encoding='utf-8')
                axioms = [c.axiom_check(log, 'FloquetInflatedRows.checked_' + k)
                          for k in binding['indices']]
                require(payload['axioms'] == axioms, 'axiom binding')

            data = {s: shard_data(s) for s in range(a.first, a.end)}
            missing = []
            for shard, item in data.items():
                path = base/f'{shard:02d}'
                if path.exists():
                    verify(shard, item)
                else:
                    missing.append(shard)
            if a.action == 'verify':
                require(not missing, 'missing shards ' + str(missing))
                print('VERIFIED', len(data), 'shards', flush=True)
                return
            if not missing:
                print('ALL SHARDS ALREADY VERIFIED', flush=True)
                return

            build = temp/'build'
            build.mkdir()
            c.atomic(build/'FloquetCore.lean', (a.project/'FloquetCore.lean').read_bytes())
            c.atomic(build/'TubeInteger.lean', (a.steps/'TubeInteger.lean').read_bytes())
            c.atomic(build/'InflatedInteger.lean', (a.steps/'InflatedInteger.lean').read_bytes())
            for module in ('FloquetCore', 'TubeInteger', 'InflatedInteger'):
                result = c.execute(exe, module+'.lean', build, build/(module+'.log'),
                                   a.timeout, a.memory_mib, module+'.olean')
                require(result['status'] == 'ok' and (build/(module+'.olean')).is_file(),
                        'dependency build failed: ' + module)
            oleans = {m: c.digest(build/(m+'.olean')) for m in
                      ('FloquetCore', 'TubeInteger', 'InflatedInteger')}
            a.out.mkdir(parents=True, exist_ok=True)
            base.mkdir(exist_ok=True)
            pending = a.out/'.pending'
            pending.mkdir(exist_ok=True)
            failures = a.out/'failures'

            def execute(shard):
                name, source, inputs, binding = data[shard]
                c.atomic(build/name, source)
                logpath = build/(name+'.log')
                result = c.execute(exe, name, build, logpath, a.timeout, a.memory_mib)
                rawlog = logpath.read_bytes()
                axioms = []
                if result['status'] == 'ok':
                    try:
                        log = rawlog.decode('utf-8')
                        axioms = [c.axiom_check(log, 'FloquetInflatedRows.checked_' + k)
                                  for k in binding['indices']]
                    except ValueError:
                        result['status'] = 'axiom_rejected'
                accepted = result['status'] == 'ok'
                payload = dict(result, status='accepted' if accepted else result['status'],
                    binding=binding, axioms=axioms, log_sha256=c.sha(rawlog),
                    dependency_oleans=oleans, limits=dict(seconds=a.timeout, memory_mib=a.memory_mib))
                stage = pending/str(uuid.uuid4())
                stage.mkdir()
                for filename, raw in ((name, source), ('inputs.json', c.canonical(inputs)+b'\n'),
                                      ('lean.log', rawlog),
                                      ('receipt.json' if accepted else 'failure.json',
                                       c.canonical(c.sign(payload, key))+b'\n')):
                    c.atomic(stage/filename, raw)
                if accepted:
                    os.replace(stage, base/f'{shard:02d}')
                    verify(shard, data[shard])
                else:
                    failures.mkdir(exist_ok=True)
                    os.replace(stage, failures/(f'{shard:02d}-'+str(uuid.uuid4())))
                print('SHARD', shard, payload['status'], result['seconds'],
                      result['peak_working_set_bytes'], flush=True)
                return accepted

            with ThreadPoolExecutor(max_workers=a.workers) as pool:
                accepted = list(pool.map(execute, missing))
            require(all(accepted), 'one or more shards failed')
    finally:
        ds.close()


if __name__ == '__main__':
    main()
