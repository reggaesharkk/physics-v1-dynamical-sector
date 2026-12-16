"""Independently replay selected signed sources with the local pinned Lean kernel."""
import argparse
import json
from pathlib import Path
import tempfile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import campaign as c


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--audit-out', type=Path, required=True)
    p.add_argument('--lean', default='lean')
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--timeout', type=float, default=240)
    p.add_argument('--memory-mib', type=int, default=1600)
    a = p.parse_args()
    c.require(0 <= a.start < a.stop <= 2400 and a.timeout > 0 and a.memory_mib > 0, 'options')
    exe, local_tc = c.toolchain(a.lean)
    policy = json.loads((c.ROOT/'policy.json').read_text(encoding='utf-8'))
    pub = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    ds = c.Dataset(a.checkpoint)
    try:
        records = []
        for k in range(a.start, a.stop):
            row = a.out/'rows'/f'{k:04d}'
            raw = json.loads((row/'receipt.json').read_text(encoding='utf-8'))
            recorded_tc = raw['payload']['binding']['toolchain']
            c.require(recorded_tc['git'] == c.TOOL_GIT and 'version 4.35.0,' in recorded_tc['version'],
                      'recorded toolchain')
            payload = c.verify_record(row, ds, k, recorded_tc, pub)
            records.append((k, row, payload))
        a.audit_out.mkdir(parents=True, exist_ok=False)
        with tempfile.TemporaryDirectory(prefix='floquet-independent-') as tmp:
            build = Path(tmp)
            c.atomic(build/'FloquetCore.lean', (c.ROOT/'FloquetCore.lean').read_bytes())
            core = c.execute(exe, 'FloquetCore.lean', build, a.audit_out/'core.log',
                             a.timeout, a.memory_mib, 'FloquetCore.olean')
            c.require(core['status'] == 'ok' and (build/'FloquetCore.olean').exists(), 'core build')
            c.atomic(build/'CoreAudit.lean', b'import FloquetCore\n#print axioms FloquetV45.wallR_eq\n')
            audit = c.execute(exe, 'CoreAudit.lean', build, a.audit_out/'core-audit.log',
                              a.timeout, a.memory_mib)
            c.require(audit['status'] == 'ok', 'core audit')
            c.axiom_check((a.audit_out/'core-audit.log').read_text(encoding='utf-8'), 'FloquetV45.wallR_eq')
            core_hash = c.digest(build/'FloquetCore.olean')
            for k, row, payload in records:
                name = f'Row{k:04d}.lean'
                c.atomic(build/name, (row/name).read_bytes())
                log = a.audit_out/f'{k:04d}.log'
                result = c.execute(exe, name, build, log, a.timeout, a.memory_mib)
                root = f'FloquetV45.Row{k:04d}.pilot_{k}_pass'
                axioms = c.axiom_check(log.read_text(encoding='utf-8'), root) if result['status'] == 'ok' else []
                report = dict(result, index=k, local_toolchain=local_tc, core_olean_sha256=core_hash,
                              source_sha256=payload['binding']['source_sha256'],
                              statement_sha256=payload['binding']['statement_sha256'],
                              input_row_sha256=payload['binding']['input_row_sha256'],
                              parent_receipt_sha256=c.digest(row/'receipt.json'), log_sha256=c.digest(log),
                              checker_sha256=c.digest(__file__), axioms=axioms)
                c.atomic(a.audit_out/f'{k:04d}.json', c.canonical(report)+b'\n')
                c.require(result['status'] == 'ok', f'kernel rejected row {k}')
                print(k, 'independently accepted', result['seconds'], flush=True)
    finally:
        ds.close()


if __name__ == '__main__':
    main()
