"""Audit signed local receipts and emit a path-free research snapshot."""
import argparse
import json
from pathlib import Path
import statistics
import sys


def main():
    p = argparse.ArgumentParser()
    for name in ('base', 'project', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    if a.out.exists():
        raise ValueError('output exists')
    sys.path.insert(0, str(a.project.resolve()))
    import campaign as c
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    policy = json.loads((a.project/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))

    def receipt(path, source, log, index=None, obj=None):
        raw = path.read_bytes()
        signed = json.loads(raw)
        if set(signed) != {'payload', 'signature'}:
            raise ValueError('receipt shape')
        public.verify(c.un64(signed['signature']), c.canonical(signed['payload']))
        v, b = signed['payload'], signed['payload']['binding']
        if v['status'] != 'accepted' or v['exit_code'] != 0 or c.digest(source) != b['source_sha256'] or \
                c.digest(log) != v['log_sha256']:
            raise ValueError('receipt binding')
        if index is not None and b['index'] != index:
            raise ValueError('index mismatch')
        if obj and c.digest(obj) != v['olean_sha256']:
            raise ValueError('object mismatch')
        return dict(receipt_sha256=c.sha(raw), source_sha256=b['source_sha256'],
                    seconds=v['seconds'], peak_working_set_bytes=v['peak_working_set_bytes'])

    roots, real, shards = {}, {}, {}
    for folder in sorted((a.base/'campaign-final/rows').iterdir()):
        if not folder.name.isdigit() or not (folder/'receipt.json').is_file():
            continue
        k = int(folder.name)
        if not 0 <= k < 2400 or str(k).zfill(4) != folder.name or str(k) in roots:
            raise ValueError('invalid root index')
        roots[str(k)] = receipt(folder/'receipt.json', folder/f'Row{k:04d}.lean', folder/'lean.log', k)
    for label, dirname, prefix in (('tube','step-campaign','Step'), ('inflated','inflated-campaign','Inflated'),
                                   ('affine','affine-campaign-v2','Affine')):
        records = {}
        for folder in sorted((a.base/dirname/'shards').iterdir()):
            if not folder.name.isdigit() or not (folder/'receipt.json').is_file():
                continue
            s = int(folder.name)
            if not 0 <= s < 48 or str(s) in records:
                raise ValueError('invalid shard')
            v = receipt(folder/'receipt.json', folder/f'{prefix}{s*50:04d}.lean', folder/'lean.log')
            b = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))['payload']['binding']
            indices = [f'{k:04d}' for k in range(s*50, s*50+50)]
            inputs = json.loads((folder/'inputs.json').read_text(encoding='utf-8'))
            if b['shard'] != s or b['indices'] != indices or set(inputs) != set(indices) or \
                    c.sha(c.canonical(inputs)) != b['inputs_sha256']:
                raise ValueError('shard binding')
            records[str(s)] = v
        shards[label] = records
    real_dir = a.base/'neutral-olean-campaign/rows'
    for folder in sorted(real_dir.iterdir()):
        if not folder.name.isdigit() or not (folder/'receipt.json').is_file():
            continue
        k = int(folder.name)
        if not 0 <= k < 2400 or str(k).zfill(4) != folder.name or str(k) in real:
            raise ValueError('invalid real index')
        real[str(k)] = receipt(folder/'receipt.json', folder/f'Neutral{k:04d}.lean', folder/'lean.log', k,
                               folder/f'Neutral{k:04d}.olean')
    def stats(records):
        seconds = [v['seconds'] for v in records.values()]
        peaks = [v['peak_working_set_bytes'] for v in records.values()]
        return dict(count=len(records), seconds_total=round(sum(seconds), 3),
                    seconds_median=statistics.median(seconds) if seconds else None,
                    seconds_max=max(seconds, default=None), peak_bytes=max(peaks, default=None))
    result = dict(schema=1, roots=roots, real_olean=real, shards=shards,
                  statistics=dict(roots=stats(roots), real_olean=stats(real),
                                  shards={k:stats(v) for k,v in shards.items()}))
    a.out.write_text(json.dumps(result, sort_keys=True, separators=(',', ':'))+'\n', encoding='utf-8', newline='\n')
    print(json.dumps(result['statistics'], sort_keys=True))


if __name__ == '__main__':
    main()
