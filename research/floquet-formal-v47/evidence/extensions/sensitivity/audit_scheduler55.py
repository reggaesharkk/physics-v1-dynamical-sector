"""Verify cgroup-aware scheduler sources and the incomplete-resume test."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def sha(raw): return hashlib.sha256(raw).hexdigest()
def canonical(obj): return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
def require(ok, message):
    if not ok: raise ValueError(message)


def main():
    p = argparse.ArgumentParser()
    for n in ('research', 'evidence'): p.add_argument('--' + n, type=Path, required=True)
    p.add_argument('--tools', type=Path, default=Path(__file__).resolve().parent)
    a = p.parse_args()
    root, e, tools = (v.resolve() for v in (a.research, a.evidence, a.tools))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root / 'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    def signed(raw):
        d = json.loads(raw); require(set(d) == {'payload', 'signature'}, 'signature shape')
        public.verify(base64.b64decode(d['signature'], validate=True), canonical(d['payload']))
        return d['payload']
    m = signed((e / 'manifest.json').read_bytes())
    require(m['format'] == 'floquet-scheduler-55-1' and m['audit_sha256'] == sha(Path(__file__).read_bytes()), 'manifest')
    files = {f.relative_to(e).as_posix(): f for f in e.rglob('*') if f.is_file() and f != e / 'manifest.json'}
    require(not any(f.is_symlink() for f in e.rglob('*')) and set(files) == set(m['files']), 'files')
    for n, f in files.items(): require(sha(f.read_bytes()) == m['files'][n], 'file ' + n)
    for n, h in m['tools'].items(): require(Path(n).name == n and sha((tools / n).read_bytes()) == h, 'tool ' + n)
    top = subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip()
    raw = subprocess.check_output(['git', 'show', m['previous_commit'] +
        ':research/floquet-formal-v47/evidence/extensions/wide50/manifest.json'], cwd=top)
    require(sha(raw) == m['previous_manifest_sha256'], 'prior manifest')
    prior = signed(raw)
    plan = signed((e / 'test-plan.json').read_bytes())
    result = signed((e / 'test-result.json').read_bytes())
    require(plan['commit'] == prior['origin_commit'] and plan['blocks'] == [5, 48] and plan['workers'] == 1 and
        plan['lean']['git'] == 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and
        plan['mathlib'] == '56a005855ea17e0b0958f73ec801ae140b0a1679' and
        plan['memory_mib'] == 2400 and plan['timeout_seconds'] == 1200 and
        plan['scheduler_sha256'] == m['tools']['run_wide_batches55.py'] and
        plan['memory_helper_sha256'] == m['tools']['memory_limits55.py'] and
        plan['runner_sha256'] == prior['tools']['run_wide51.py'] and
        plan['generator_sha256'] == prior['tools']['generate_wide50.py'], 'plan')
    require(result['plan_sha256'] == sha(canonical(plan)) and result['mode'] == 'final' and
        result['verify_only'] and result['exit_code'] != 0 and result['status'] == 'failed' and
        result['log_sha256'] == m['original_test_log_sha256'] and
        b'missing object Chunk0000' in (e / 'test-excerpt.txt').read_bytes(), 'incomplete verification')
    print('VERIFIED scheduler sources and expected rejection of an incomplete campaign')


if __name__ == '__main__': main()
