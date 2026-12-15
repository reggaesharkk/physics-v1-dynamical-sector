import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

p = argparse.ArgumentParser()
p.add_argument('--lean', default='lean')
p.add_argument('--out', type=Path, default=Path('work/pilot_replay'))
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
a.out.mkdir(parents=True, exist_ok=True)
version = subprocess.check_output([a.lean, '--version'], text=True).strip()
if 'version 4.35.0' not in version:
    raise SystemExit('Lean 4.35.0 required')
for k in (0, 799, 1599, 2399):
    source = root/'pilots'/f'Pilot{k}.lean'
    start = time.monotonic()
    result = subprocess.run([a.lean, str(source)], capture_output=True,
                            text=True, encoding='utf-8', errors='replace', timeout=600)
    log = result.stdout + result.stderr
    matches = re.findall(r"'FloquetV45.pilot_"+str(k)+r"_pass' depends on axioms: \[([^\]]*)\]", log)
    allowed = {'propext', 'Classical.choice', 'Quot.sound'}
    ok = (result.returncode == 0 and len(matches) == 1
          and {x.strip() for x in matches[0].split(',')} <= allowed and 'sorryAx' not in log)
    (a.out/f'Pilot{k}.log').write_text(log, encoding='utf-8')
    print(json.dumps(dict(index=k, accepted=ok, exit_code=result.returncode,
          seconds=round(time.monotonic()-start, 3),
          source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())), flush=True)
    if not ok:
        raise SystemExit(1)
