"""Verify the four real-flow pilots, reusing authenticated successful receipts."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/'package'))
import campaign as c
from generate_closure_row import render
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

INDICES = (0, 799, 1599, 2399)
ROOTS = ('variation', 'flow_variation', 'canonical_center_certificate', 'canonical_flow_step_certificate')


def check_log(raw, k):
    text = raw.decode('utf-8')
    names = [f'FloquetV45.Row{k:04d}.pilot_{k}_pass',
             f'FloquetStepRows.checked_{k:04d}', f'FloquetInflatedRows.checked_{k:04d}']
    names += [f'FloquetBound.Row{k:04d}.{n}' for n in ROOTS]
    return {n: c.axiom_check(text, n) for n in names}


def main():
    checkpoint = Path(os.environ['FLOQUET_CHECKPOINT'])
    key = Ed25519PrivateKey.from_private_bytes((BASE/'private/signing.key').read_bytes())
    policy = json.loads((BASE/'package/policy.json').read_text(encoding='utf-8'))
    pub = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    c.require(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
              == c.un64(policy['public_key']), 'signing key')
    lean, tc = c.toolchain(shutil.which('lean'))
    mathlib = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=BASE/'mathlib', text=True).strip()
    c.require(mathlib == '56a005855ea17e0b0958f73ec801ae140b0a1679', 'mathlib commit')
    ds = c.Dataset(checkpoint)
    out = BASE/'closure-results'
    out.mkdir(exist_ok=True)
    files = [Path(__file__).resolve(), BASE/'closure-tools/generate_closure_row.py',
             BASE/'closure-tools/generate_step_bindings.py',
             BASE/'extra/CanonicalCenter0000.lean', BASE/'extra/CanonicalStep0000.lean']
    binding_files = {str(p.relative_to(BASE)).replace('\\', '/'): c.digest(p) for p in files}
    failed = 0
    try:
        for k in INDICES:
            row = BASE/'campaign-final/rows'/f'{k:04d}'
            original = c.verify_record(row, ds, k, tc, pub)
            source = render(k, (row/f'Row{k:04d}.lean').read_text(encoding='utf-8'), BASE/'extra')
            path = out/f'Closure{k:04d}.lean'
            prior = BASE/'closure-pilots'/path.name
            c.require(prior.read_text(encoding='utf-8') == source, 'pilot source differs from generation')
            binding = dict(domain='floquet-real-step-pilot-v1', index=k, toolchain=tc, mathlib=mathlib,
                checkpoint_sha256=c.CHECKPOINT, input_row_sha256=original['binding']['input_row_sha256'],
                root_receipt_sha256=c.digest(row/'receipt.json'), source_sha256=c.sha(source.encode()),
                files_sha256=binding_files)
            receipt = out/f'Closure{k:04d}.receipt.json'
            log = out/f'Closure{k:04d}.log'
            if receipt.exists():
                signed = json.loads(receipt.read_text(encoding='utf-8'))
                pub.verify(c.un64(signed['signature']), c.canonical(signed['payload']))
                p = signed['payload']
                c.require(p['binding'] == binding and p['status'] == 'accepted' and p['exit_code'] == 0
                    and p['log_sha256'] == c.digest(log) and p['axioms'] == check_log(log.read_bytes(), k)
                    and c.digest(path) == binding['source_sha256'], 'invalid resume receipt')
                print(k, 'verified', flush=True)
                continue
            if k == 0:
                # The original pilot was already accepted. Its historical log is retained.
                print(k, 'historical kernel verdict retained', flush=True)
                continue
            c.atomic(path, source.encode())
            start, peak, status = time.monotonic(), 0, 'error'
            with log.open('wb') as f:
                p = subprocess.Popen([lean, '-j', '1', '-M', '2400', '-R', str(out), str(path)],
                    cwd=BASE/'mathlib', stdout=f, stderr=subprocess.STDOUT)
                while p.poll() is None:
                    peak = max(peak, c.rss(p.pid, p))
                    if peak > 2400*2**20 or time.monotonic()-start > 900:
                        status = 'memory_limit' if peak > 2400*2**20 else 'timeout'
                        p.kill()
                        break
                    time.sleep(.1)
                code = p.wait()
            axioms = {}
            if status == 'error' and code == 0:
                try:
                    axioms = check_log(log.read_bytes(), k)
                    status = 'accepted'
                except ValueError:
                    status = 'axiom_rejected'
            payload = dict(binding=binding, status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                           peak_working_set_bytes=peak, log_sha256=c.digest(log), axioms=axioms)
            if status == 'accepted':
                c.atomic(receipt, c.canonical(c.sign(payload, key))+b'\n')
            else:
                c.atomic(out/f'Closure{k:04d}.failure.json', c.canonical(payload)+b'\n')
                failed += 1
            print(k, status, code, payload['seconds'], peak, flush=True)
    finally:
        ds.close()
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
