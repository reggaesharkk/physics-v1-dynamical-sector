"""Inventory exact accepted real-step roots from signed source-only evidence.

This checks signatures, source and kernel-log bindings. It performs no integer
replay and does not claim that the remaining step certificates exist.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--extra', type=Path)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    root = a.research.resolve()
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=root,text=True).strip()
    if git('rev-parse','HEAD') != a.commit:
        raise ValueError('checkout')
    sys.path[:0] = [str(root),str(root/'evidence/extensions/sensitivity')]
    import campaign as c
    from generate_center_block22 import canonical, require, sha
    from generate_real_batch30 import render as batch_source
    from run_center_blocks22 import ALLOWED, LEAN, MATHLIB, digest, roots
    public = Ed25519PublicKey.from_public_bytes(c.un64(json.loads((root/'policy.json').read_text())['public_key']))
    ext = root/'evidence/extensions'
    records = {}
    def signed(path):
        doc = json.loads(path.read_text(encoding='utf-8'))
        require(set(doc) == {'payload','signature'}, 'receipt shape')
        public.verify(c.un64(doc['signature']),canonical(doc['payload']))
        v = doc['payload']
        if 'origin_commit' in v:
            require(subprocess.run(['git','merge-base','--is-ancestor',v['origin_commit'],a.commit],
                cwd=root).returncode == 0, 'origin')
        return v
    def logcheck(path, expected):
        require(roots(path.read_text(encoding='utf-8').replace('\r\n','\n'),len(expected)) == expected, 'kernel log')
        require(all(set(v) <= ALLOWED for v in expected.values()), 'axioms')
    def add(k, name, receipt, seconds, peak, axioms):
        require(k not in records, 'duplicate index')
        records[k] = dict(index=k,root=name,verdict='accepted',axioms=axioms,
            receipt_sha256=digest(receipt),seconds=seconds,peak_working_set_bytes=peak)
    for folder in sorted(ext.glob('neutral*/rows/*')):
        receipt = folder/'receipt.json'
        if not receipt.is_file():
            continue
        v = signed(receipt)
        b = v['binding']
        k = int(folder.name)
        require(v['status'] == 'accepted' and b['index'] == k and b['toolchain']['git'] == LEAN and
            b['mathlib'] == MATHLIB and b['root_receipt_sha256'] == digest(root/'evidence/rows'/f'{k:04d}'/'receipt.json'), 'historical binding')
        name = f'FloquetBound.Row{k:04d}.certified_step'
        if 'modules' in v:
            n = f'NeutralSplit{k:04d}'
            m = v['modules'][n]
            require(m['exit_code'] == 0 and b['source_sha256'] == digest(folder/(n+'.lean')) and
                b['row_source_sha256'] == digest(root/'evidence/rows'/f'{k:04d}'/f'Row{k:04d}.lean') and
                m['log_sha256'] == digest(folder/(n+'.log')) and name in m['axioms'], 'split binding')
            logcheck(folder/(n+'.log'),m['axioms'])
            add(k,name,receipt,m['seconds'],m['peak_working_set_bytes'],m['axioms'][name])
        else:
            require(v['exit_code'] == 0 and b['source_sha256'] == digest(folder/f'Neutral{k:04d}.lean') and
                v['log_sha256'] == digest(folder/'lean.log') and name in v['axioms'], 'row binding')
            logcheck(folder/'lean.log',v['axioms'])
            add(k,name,receipt,v['seconds'],v['peak_working_set_bytes'],v['axioms'][name])
    f = ext/'generated-pilot31/batches/0165'
    v = signed(f/'receipt.json')
    b, result = v['binding'],v['result']
    require(b['first'] == 165 and b['source_sha256'] == sha(batch_source(165).encode()) and
        result['status'] == 'accepted' and result['exit_code'] == 0 and result['log_sha256'] == digest(f/'lean.log'), 'batch')
    logcheck(f/'lean.log',result['roots'])
    for k in range(166,170):
        name = f'FloquetConcreteBatch.B0165.certificate_{k:04d}'
        require(name in result['roots'], 'batch root')
        add(k,name,f/'receipt.json',result['seconds'],result['peak_working_set_bytes'],result['roots'][name])
    bench = ext/'benchmark33'
    att = signed(bench/'attestation.json')
    require(att['report_sha256'] == digest(bench/'report.json') and att['source_sha256'] == digest(bench/'Chunk0170.lean')
        and att['log_sha256'] == digest(bench/'lean.log'), 'benchmark attestation')
    br = json.loads((bench/'report.json').read_text(encoding='utf-8'))
    require(br['status'] == 'accepted' and br['exit_code'] == 0, 'benchmark')
    logcheck(bench/'lean.log',br['roots'])
    for k in (170,171):
        name = f'FloquetConcreteChunk.C0170.certificate_{k:04d}'
        require(name in br['roots'], 'benchmark root')
        add(k,name,bench/'attestation.json',br['seconds'],br['peak_working_set_bytes'],br['roots'][name])
    chunks = [(172,ext/'chunk-pilot35')]
    extra = a.extra or ext/'chunks-checked37'
    chunks += [(k,extra/'chunks'/f'{k:04d}') for k in (162,164,174)]
    for first, f in chunks:
        v = signed(f/'receipt.json')
        b, result = v['binding'],v['result']
        require(b['first'] == first and b['source_sha256'] == digest(f/f'Chunk{first:04d}.lean') and
            result['status'] == 'accepted' and result['exit_code'] == 0 and result['log_sha256'] == digest(f/'lean.log'), 'chunk')
        logcheck(f/'lean.log',result['roots'])
        for k in range(first,first+2):
            if k in records:
                continue
            name = f'FloquetConcreteChunk.C{first:04d}.certificate_{k:04d}'
            require(name in result['roots'], 'chunk root')
            add(k,name,f/'receipt.json',result['seconds'],result['peak_working_set_bytes'],result['roots'][name])
    expected = set(range(176)) | {799,1200,1201,1202,1203,1204,1599,2399}
    require(set(records) == expected, 'unexpected coverage')
    result = dict(schema=1,scope='accepted real-step certificates only',accepted_count=len(records),
        remaining_count=2400-len(records),records=[records[k] for k in sorted(records)],
        remaining_indices=[k for k in range(2400) if k not in records])
    with a.output.open('xb') as f:
        f.write(canonical(result)+b'\n')
    print('VERIFIED_COVERAGE',len(records),'remaining',2400-len(records))


if __name__ == '__main__':
    main()
