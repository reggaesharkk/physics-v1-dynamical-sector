"""Resumable kernel campaign. Only signed successful receipts can be resumed."""
import argparse
import base64
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from generate import ROOT, CHECKPOINT, Dataset, canonical, require, sha
from shared import statement

FILES = ('campaign.py', 'generate.py', 'shared.py', 'lean_chunk.py',
         'FloquetCore.lean', 'root_statement.txt', 'policy.json')
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}
FORBIDDEN = re.compile(r'\b(?:sorry|sorryAx|admit|axiom|unsafe|native_decide)\b')
TOOL_GIT = 'eb6cafb7290e8bd5f2937522d8d804f58f02bafc'

def b64(raw):
    return base64.b64encode(raw).decode('ascii')
def un64(s):
    return base64.b64decode(s, validate=True)
def digest(path):
    return sha(Path(path).read_bytes())
def atomic(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.partial-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def toolchain(lean):
    version = subprocess.check_output([lean, '--version'], text=True).strip()
    git = subprocess.check_output([lean, '--githash'], text=True).strip()
    require('version 4.35.0,' in version and git == TOOL_GIT, 'Lean toolchain')
    prefix = Path(subprocess.check_output([lean, '--print-prefix'], text=True).strip())
    exe = prefix/'bin'/('lean.exe' if os.name == 'nt' else 'lean')
    return str(exe), dict(version=version, git=git, executable_sha256=digest(exe))

def rss(pid, process):
    if os.name == 'nt':
        from ctypes import wintypes as w
        class PMC(ctypes.Structure):
            _fields_ = [('cb', w.DWORD), ('faults', w.DWORD)] + [
                (n, ctypes.c_size_t) for n in ('peak', 'working', 'qp', 'qpp', 'qn', 'qnp', 'page', 'peakpage')]
        m = PMC()
        m.cb = ctypes.sizeof(m)
        if ctypes.windll.psapi.GetProcessMemoryInfo(w.HANDLE(int(process._handle)), ctypes.byref(m), m.cb):
            return m.peak
    else:
        try:
            for line in Path(f'/proc/{pid}/status').read_text().splitlines():
                if line.startswith('VmHWM:'):
                    return int(line.split()[1])*1024
        except FileNotFoundError:
            pass
    return 0

def execute(exe, filename, cwd, logfile, timeout, memory, output=None):
    env = os.environ.copy()
    for name in ('LEAN_PATH', 'LEAN_SRC_PATH', 'LEAN_SYSROOT', 'LEAN_OPTS'):
        env.pop(name, None)
    env['LEAN_PATH'] = str(cwd.resolve())
    start, peak, status = time.monotonic(), 0, 'error'
    with logfile.open('wb') as log:
        command = [exe, '-j', '1', '-M', str(memory)]
        if output:
            command += ['-o', output]
        p = subprocess.Popen(command + [filename],
                             cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
        while p.poll() is None:
            peak = max(peak, rss(p.pid, p))
            if peak > memory*1024*1024:
                status = 'memory_limit'
                p.kill()
                break
            if time.monotonic()-start > timeout:
                status = 'timeout'
                p.kill()
                break
            time.sleep(.1)
        code = p.wait()
    output = logfile.read_text(encoding='utf-8', errors='replace')
    if status == 'error':
        if code == 0:
            status = 'ok'
        elif re.search(r'out of memory|maximum memory|memory limit|allocation failed', output, re.I):
            status = 'memory_limit'
    return dict(status=status, exit_code=code, seconds=round(time.monotonic()-start, 3),
                peak_working_set_bytes=peak)

def axiom_check(log, root):
    require('sorryAx' not in log, 'sorryAx')
    empty = re.findall(r"'" + re.escape(root) + r"' does not depend on any axioms", log)
    matches = re.findall(r"'" + re.escape(root) + r"' depends on axioms: \[([^\]]*)\]", log)
    if len(empty) == 1 and not matches:
        return []
    require(not empty, 'ambiguous axiom verdict')
    require(len(matches) == 1, 'missing or duplicate axiom verdict')
    axioms = {a.strip() for a in matches[0].split(',') if a.strip()}
    require(axioms <= ALLOWED, 'unapproved axioms')
    return sorted(axioms)

def bindings(ds, k, source, tc):
    require(not FORBIDDEN.search(source), 'forbidden proof construct')
    stmt = statement(source, k)
    require(stmt == ds.expected_statement(k), 'weakened theorem statement')
    require(f'namespace FloquetV45.Row{k:04d}' in source, 'namespace')
    return dict(index=k, checkpoint_sha256=CHECKPOINT, input_row_sha256=ds.input_hash(k),
                source_sha256=sha(source.encode('utf-8')), statement_sha256=sha(stmt.encode('utf-8')),
                files_sha256={f:digest(ROOT/f) for f in FILES}, toolchain=tc)

def sign(payload, key):
    return dict(payload=payload, signature=b64(key.sign(canonical(payload))))

def verify_record(path, ds, k, tc, public):
    require(not path.is_symlink() and all(not p.is_symlink() for p in path.iterdir()),
            'symlink in receipt')
    require({p.name for p in path.iterdir()} == {f'Row{k:04d}.lean', 'lean.log', 'receipt.json'},
            'unexpected receipt files')
    receipt = json.loads((path/'receipt.json').read_text(encoding='utf-8'))
    require(set(receipt) == {'payload', 'signature'}, 'receipt shape')
    payload = receipt['payload']
    public.verify(un64(receipt['signature']), canonical(payload))
    require(payload.get('status') == 'accepted' and payload.get('exit_code') == 0, 'not accepted')
    require(re.fullmatch(r'[0-9a-f]{64}', payload.get('core_olean_sha256', '')),
            'missing core artifact binding')
    src = (path/f'Row{k:04d}.lean').read_bytes()
    source = src.decode('utf-8')
    expected = bindings(ds, k, source, tc)
    require(payload['binding'] == expected, 'receipt binding')
    require(payload['log_sha256'] == digest(path/'lean.log'), 'log hash')
    root = f'FloquetV45.Row{k:04d}.pilot_{k}_pass'
    require(payload['axioms'] == axiom_check((path/'lean.log').read_text(encoding='utf-8'), root),
            'axiom binding')
    return payload

def run_one(k, source, ds, tc, key, build, out, exe, timeout, memory, core_hash):
    name = f'Row{k:04d}.lean'
    bind = bindings(ds, k, source, tc)
    atomic(build/name, source.encode('utf-8'))
    log = build/f'{k:04d}.log'
    result = execute(exe, name, build, log, timeout, memory)
    rawlog = log.read_bytes()
    text = rawlog.decode('utf-8', errors='replace')
    axioms = []
    if result['status'] == 'ok':
        try:
            axioms = axiom_check(text, f'FloquetV45.Row{k:04d}.pilot_{k}_pass')
        except ValueError:
            result['status'] = 'axiom_rejected'
    accepted = result['status'] == 'ok'
    payload = dict(result, status='accepted' if accepted else result['status'],
                   core_olean_sha256=core_hash, limits=dict(seconds=timeout, memory_mib=memory),
                   binding=bind, axioms=axioms, log_sha256=sha(rawlog))
    path = (out/'rows'/f'{k:04d}' if accepted else
            out/'failures'/f'{k:04d}'/str(uuid.uuid4()))
    path.mkdir(parents=True, exist_ok=True)
    atomic(path/name, source.encode('utf-8'))
    atomic(path/'lean.log', rawlog)
    dest = path/'receipt.json' if accepted else path/'failure.json'
    atomic(dest, canonical(sign(payload, key))+b'\n')
    print(k, payload['status'], result['seconds'], result['peak_working_set_bytes'], flush=True)
    return accepted

def main():
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['run', 'verify'])
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--lean', default='lean')
    p.add_argument('--key-file', type=Path)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--batch-size', type=int, default=8)
    p.add_argument('--timeout', type=float, default=240)
    p.add_argument('--memory-mib', type=int, default=1600)
    a = p.parse_args()
    require(0 <= a.start < a.stop <= 2400 and a.workers > 0 and a.batch_size > 0
            and a.timeout > 0 and a.memory_mib > 0, 'options')
    policy = json.loads((ROOT/'policy.json').read_text())
    public = Ed25519PublicKey.from_public_bytes(un64(policy['public_key']))
    exe, tc = toolchain(a.lean)
    ds = Dataset(a.checkpoint)
    try:
        rows = a.out/'rows'
        if rows.exists():
            for pth in rows.iterdir():
                require(pth.is_dir() and not pth.is_symlink() and
                        re.fullmatch(r'\d{4}', pth.name) and 0 <= int(pth.name) < 2400, 'row directory')
        missing = []
        for k in range(a.start, a.stop):
            path = rows/f'{k:04d}'
            if (path/'receipt.json').exists():
                verify_record(path, ds, k, tc, public)
            else:
                missing.append(k)
        if a.action == 'verify':
            require(not missing, f'missing rows {missing[:12]}')
            print('VERIFIED', a.stop-a.start)
            return
        raw = a.key_file.read_bytes() if a.key_file else un64(os.environ['FLOQUET_V47_SIGNING_KEY'])
        key = Ed25519PrivateKey.from_private_bytes(raw)
        pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        require(pub == un64(policy['public_key']), 'signing key does not match policy')
        failures = 0
        with tempfile.TemporaryDirectory(prefix='floquet-kernel-') as tmp:
            build = Path(tmp)
            atomic(build/'FloquetCore.lean', (ROOT/'FloquetCore.lean').read_bytes())
            core = execute(exe, 'FloquetCore.lean', build, build/'core.log', a.timeout,
                           a.memory_mib, 'FloquetCore.olean')
            require(core['status'] == 'ok' and (build/'FloquetCore.olean').exists(), 'core build')
            atomic(build/'CoreAudit.lean',
                   b'import FloquetCore\n#print axioms FloquetV45.wallR_eq\n')
            audit = execute(exe, 'CoreAudit.lean', build, build/'audit.log', a.timeout, a.memory_mib)
            require(audit['status'] == 'ok', 'core audit')
            axiom_check((build/'audit.log').read_text(encoding='utf-8'), 'FloquetV45.wallR_eq')
            core_hash = digest(build/'FloquetCore.olean')
            with ThreadPoolExecutor(max_workers=a.workers) as pool:
                for start in range(0, len(missing), a.batch_size):
                    batch = missing[start:start+a.batch_size]
                    sources = ds.generate(batch)
                    futures = [pool.submit(run_one, k, sources[k], ds, tc, key, build,
                               a.out, exe, a.timeout, a.memory_mib, core_hash) for k in batch]
                    failures += sum(not f.result() for f in futures)
        require(failures == 0, f'{failures} failed rows')
        print('ACCEPTED', a.stop-a.start)
    finally:
        ds.close()

if __name__ == '__main__':
    main()
