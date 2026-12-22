"""Remove absolute Lean source paths from measured logs and bind both hashes."""
import argparse
import hashlib
import json
from pathlib import Path
import re


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    p = argparse.ArgumentParser()
    for n in ('manifest', 'raw-logs', 'destination', 'output-manifest'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads(a.manifest.read_text(encoding='utf-8'))
    a.destination.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(rb'(?m)^(?:[A-Za-z]:[\\/]|/)[^\r\n]*[\\/](?P<file>[^\\/:\r\n]+\.lean)(?=:\d+:\d+:)')
    for item in manifest['modules']:
        name = item['module']
        if not re.fullmatch('[A-Za-z_][A-Za-z_0-9]*', name):
            raise ValueError('module name')
        raw = (a.raw_logs/(name+'.log')).read_bytes()
        if sha(raw) != item['log_sha256']:
            raise ValueError('raw log hash '+name)
        clean = pattern.sub(lambda m: m.group('file'), raw)
        item['raw_log_sha256'] = sha(raw)
        item['log_sha256'] = sha(clean)
        (a.destination/(name+'.log')).write_bytes(clean)
    manifest['log_policy'] = 'Absolute Lean source paths replaced by basenames'
    a.output_manifest.write_text(json.dumps(manifest, sort_keys=True, separators=(',', ':'))+'\n',
                                 encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
