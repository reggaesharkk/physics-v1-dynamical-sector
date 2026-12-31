"""Verify signed split sources and exact statements without rerunning Lean."""
import argparse
import json
from pathlib import Path
import re
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from split_source14 import STATEMENT, render, roots


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def load(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--checkpoint', type=Path)
    a = p.parse_args()
    root = a.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    sys.path.insert(0, str(root))
    import campaign as c
    from shared import statement
    public = Ed25519PublicKey.from_public_bytes(c.un64(load(root/'policy.json')['public_key']))
    dep_path = root/'evidence/extensions/neutral-olean-samples/dependencies-existing-local.json'
    dep = load(dep_path)
    require(dep['lean_git'] == c.TOOL_GIT and dep['mathlib_git'] ==
            '56a005855ea17e0b0958f73ec801ae140b0a1679', 'dependency identity')
    index = load(sens/'split34-index.json')
    require(index['schema'] == 1, 'index schema')
    folder = root/'evidence/extensions/neutral-split-sources34/rows'
    require(not folder.is_symlink() and {p.name for p in folder.iterdir()} ==
            {f'{int(k):04d}' for k in index['rows']}, 'missing or extra split rows')
    generators = ('split_campaign14.py', 'split_source14.py', 'generate_neutral_row.py', 'generate_closure_row.py',
                  'generate_step_bindings.py', 'checked_neutral_campaign.py', 'compact_olean.py', 'build_analytic7.py',
                  'CanonicalCenter0000.lean', 'CanonicalStep0000.lean', 'CanonicalNeutralStep0000.lean',
                  'AutonomousNeutral.lean', 'CertifiedSteps.lean')
    files14 = {n: c.digest(sens/n) for n in generators}

    def signed(path):
        s = load(path)
        require(set(s) == {'payload', 'signature'}, 'receipt shape')
        public.verify(c.un64(s['signature']), c.canonical(s['payload']))
        return s['payload']

    ds = c.Dataset(a.checkpoint) if a.checkpoint else None
    try:
        for key, entry in index['rows'].items():
            k = int(key)
            require(0 <= k < 2400 and str(k) == key and entry['version'] in (14, 15), 'row index')
            dest = folder/f'{k:04d}'
            row = root/'evidence/rows'/f'{k:04d}'
            names = (f'Row{k:04d}', f'NeutralSplit{k:04d}')
            require(not dest.is_symlink() and all(not p.is_symlink() for p in dest.iterdir()) and
                    {p.name for p in dest.iterdir()} == {'receipt.json'} | {n+'.log' for n in names} | {names[1]+'.lean'},
                    'split layout')
            require(c.digest(dest/'receipt.json') == entry['receipt_sha256'], 'split receipt hash')
            v, r = signed(dest/'receipt.json'), signed(row/'receipt.json')
            rb, b = r['binding'], v['binding']
            tc = b['toolchain']
            require(set(tc) == {'git', 'version', 'executable_sha256'} and tc['git'] == c.TOOL_GIT and
                    'version 4.35.0,' in tc['version'] and re.fullmatch('[0-9a-f]{64}', tc['executable_sha256']),
                    'toolchain identity')
            row_text = (row/(names[0]+'.lean')).read_text(encoding='utf-8')
            source, original = render(k, row_text, sens)
            require(not c.FORBIDDEN.search(row_text) and not c.FORBIDDEN.search(source) and
                    r['status'] == 'accepted' and r['exit_code'] == 0 and rb['index'] == k and
                    rb['source_sha256'] == c.digest(row/(names[0]+'.lean')) and
                    rb['statement_sha256'] == c.sha(statement(row_text, k).encode()) and
                    r['log_sha256'] == c.digest(row/'lean.log') and
                    r['axioms'] == c.axiom_check((row/'lean.log').read_text(encoding='utf-8'), roots(k)[0]), 'root binding')
            if ds:
                c.verify_record(row, ds, k, rb['toolchain'], public)
            files = files14 if entry['version'] == 14 else {**files14, 'split_campaign15.py': c.digest(sens/'split_campaign15.py')}
            expected = dict(domain='floquet-real-step-split-v1', index=k, toolchain=tc, mathlib=dep['mathlib_git'],
                checkpoint_sha256=c.CHECKPOINT, input_row_sha256=rb['input_row_sha256'],
                root_receipt_sha256=c.digest(row/'receipt.json'), row_source_sha256=c.sha(row_text.encode()),
                source_sha256=c.sha(source.encode()), original_source_sha256=c.sha(original.encode()),
                statement_sha256=c.sha(STATEMENT.encode()), dependencies_sha256=c.digest(dep_path), files_sha256=files)
            require(b == expected and v['status'] == 'accepted' and set(v['modules']) == set(names), 'split binding')
            for n, expected_roots in zip(names, (roots(k)[:1], roots(k)), strict=True):
                m = v['modules'][n]
                require(m['status'] == 'accepted' and m['exit_code'] == 0 and
                        c.digest((row if n == names[0] else dest)/(n+'.lean')) == (expected['row_source_sha256'] if n == names[0] else expected['source_sha256']) and
                        c.digest(dest/(n+'.log')) == m['log_sha256'] and
                        re.fullmatch('[0-9a-f]{64}', m['olean_sha256']) and
                        re.fullmatch('[0-9a-f]{64}', m['compressed_sha256']) and 0 < m['uncompressed_bytes'] <= 128*2**20 and
                        m['axioms'] == {n0: c.axiom_check((dest/(n+'.log')).read_text(encoding='utf-8'), n0)
                                        for n0 in expected_roots}, 'module binding')
        print('VERIFIED_SIGNED_SPLIT34', len(index['rows']))
    finally:
        if ds:
            ds.close()


if __name__ == '__main__':
    main()
