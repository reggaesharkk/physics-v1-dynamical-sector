"""Resolve signed, additive wide-certificate history without arithmetic replay."""
import json

def history(commit, name, gitshow, signed, sha, width):
    raw = gitshow(commit, name + '/manifest.json')
    m = signed(raw)
    if name == 'wide50':
        shard = signed(gitshow(m['previous_commit'], 'shard47/manifest.json'))
        cr = gitshow(m['previous_commit'], 'shard47/coverage.json')
        if sha(cr) != shard['files']['coverage.json']: raise ValueError('shard coverage')
        coverage = json.loads(cr)
        oldraw = gitshow(coverage['previous']['commit'], coverage['previous']['path'].split('extensions/', 1)[1])
        if sha(oldraw) != coverage['previous']['sha256']: raise ValueError('previous coverage')
        older = json.loads(oldraw); base = older['previous']
        baseraw = gitshow(base['commit'], base['path'].split('extensions/', 1)[1])
        if sha(baseraw) != base['sha256']: raise ValueError('base coverage')
        seen = {x['index'] for x in json.loads(baseraw)['records'] + older['new_records'] + coverage['new_records']}
        chunks, shards = {}, {}
    else:
        if name not in ('wide54', 'wide56') and not name.startswith('wide58'):
            raise ValueError('history name')
        prevname = {'wide54': 'wide50', 'wide56': 'wide54'}.get(name, m.get('previous_name'))
        prevraw, _, seen, chunks, shards = history(m['previous_commit'], prevname, gitshow, signed, sha, width)
        if sha(prevraw) != m['previous_manifest_sha256']: raise ValueError('previous manifest hash')
        seen, chunks, shards = set(seen), dict(chunks), dict(shards)
    starts = m['starts']; all_indices = [i for k in starts for i in range(k, k + width(k))]
    if len(all_indices) != len(set(all_indices)) or set(starts).intersection(chunks): raise ValueError('duplicate chunks')
    new = [i for i in all_indices if i not in seen]
    reused = [i for i in all_indices if i in seen]
    if new != m['indices'] or reused != m.get('reused_indices', []): raise ValueError('index history')
    for k in starts: chunks[k] = (commit, name)
    for b in m.get('shards', []):
        if b in shards: raise ValueError('duplicate shard')
        shards[b] = (commit, name)
    seen.update(new)
    if len(seen) != m['accepted_count'] or 2400 - len(seen) != m['remaining_count']:
        raise ValueError('coverage count')
    return raw, m, seen, chunks, shards
