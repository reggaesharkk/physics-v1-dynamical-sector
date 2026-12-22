"""Verify historical shards or run new ones with portable signed row inputs."""
import argparse
import json
from pathlib import Path
import re
import runpy
import shutil
import sys

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def main():
    p = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    p.add_argument('--script', type=Path, required=True)
    p.add_argument('--project', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--first', type=int, required=True)
    p.add_argument('--end', type=int, required=True)
    p.add_argument('--historical', action='store_true')
    a, rest = p.parse_known_args()
    script = a.script.resolve()
    if not script.is_relative_to((a.project/'evidence/extensions').resolve()) or script.name not in (
            'step_campaign.py', 'inflated_campaign.py', 'affine_campaign.py'):
        raise ValueError('unrecognized shard script')
    sys.path.insert(0, str(a.project.resolve()))
    import campaign as c
    policy = json.loads((a.project/'policy.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))
    original_verify = c.verify_record

    def recorded(path):
        signed = json.loads((path/'receipt.json').read_text(encoding='utf-8'))
        public.verify(c.un64(signed['signature']), c.canonical(signed['payload']))
        tc = signed['payload']['binding']['toolchain']
        c.require(set(tc) == {'git', 'version', 'executable_sha256'} and tc['git'] == c.TOOL_GIT and
                  'version 4.35.0,' in tc['version'] and re.fullmatch('[0-9a-f]{64}', tc['executable_sha256']),
                  'historical toolchain')
        return tc

    def portable_verify(path, ds, k, tc, key):
        return original_verify(path, ds, k, recorded(path), key)

    c.verify_record = portable_verify
    if a.historical:
        c.require(rest and rest[0] == 'verify', 'historical mode is verification only')
        historical = recorded(a.out/'shards'/f'{a.first:02d}')
        for shard in range(a.first, a.end):
            c.require(recorded(a.out/'shards'/f'{shard:02d}') == historical, 'mixed historical toolchains')
        lean = shutil.which('lean')
        c.require(lean is not None, 'Lean required')
        c.toolchain = lambda unused: (lean, historical)
    sys.argv = [str(a.script), *rest, '--project', str(a.project), '--out', str(a.out),
                '--first', str(a.first), '--end', str(a.end)]
    runpy.run_path(str(script), run_name='__main__')


if __name__ == '__main__':
    main()
