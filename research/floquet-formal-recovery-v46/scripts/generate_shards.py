"""Generate and kernel-check resumable V45-equivalent shards from the private checkpoint."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
import types
import zipfile
from lean_chunk import transform

CHECKPOINT = 'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018'
def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', type=Path, required=True)
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--out', type=Path, default=Path('work/lean_shards'))
    p.add_argument('--lean', default='lean')
    p.add_argument('--generate-only', action='store_true')
    args = p.parse_args()
    raw = args.checkpoint.read_bytes()
    if sha(raw) != CHECKPOINT or not 0 <= args.start < args.stop <= 2400:
        raise ValueError('checkpoint hash or range')
    args.out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        a = zipfile.ZipFile(io.BytesIO(z.read('FLOQUET_EXACT_V37.zip')))
        b = zipfile.ZipFile(io.BytesIO(z.read('FLOQUET_LEDGER_V44.zip')))
        with tempfile.TemporaryDirectory() as tmp:
            mod = types.ModuleType('v45')
            # The pinned checkpoint supplies the original generator and definitions.
            os.environ['FLOQUET_ROOT'] = tmp
            src = z.read('floquet_v45_colab.py').decode('utf-8')
            src = src.replace("d=json.loads(z.read('full.json'));", "d=DATA;")
            exec(compile(src, 'pinned-v45-generator', 'exec'), mod.__dict__)
            mod.DATA = json.loads(a.read('full.json'))
            mod.OUT = Path(tmp)
            for k in range(args.start, args.stop):
                receipt = args.out / f'{k:04d}.json'
                lean = args.out / f'Pilot{k}.lean'
                log = args.out / f'Pilot{k}.log'
                if receipt.exists() and lean.exists() and log.exists():
                    old = json.loads(receipt.read_text())
                    if (old.get('accepted') and old.get('checkpoint') == CHECKPOINT
                            and old.get('source_sha256') == sha(lean.read_bytes())
                            and old.get('log_sha256') == sha(log.read_bytes())
                            and old.get('generator_sha256') == sha(Path(__file__).read_bytes())
                            and old.get('chunker_sha256') == sha(Path(__file__).with_name('lean_chunk.py').read_bytes())):
                        print('RESUMED', k, flush=True)
                        continue
                mod.PILOT = (k,)
                paths = mod.generate45(a, b)
                source = transform(paths[0][0].read_text(encoding='utf-8'))
                lean.write_text(source, encoding='utf-8', newline='\n')
                if args.generate_only:
                    continue
                t = time.monotonic()
                run = subprocess.run([args.lean, str(lean)], capture_output=True,
                                     text=True, encoding='utf-8', errors='replace', timeout=600)
                output = run.stdout + run.stderr
                log.write_text(output, encoding='utf-8', newline='\n')
                axioms = re.findall(r"'FloquetV45.pilot_"+str(k)+r"_pass' depends on axioms: \[([^\]]*)\]", output)
                allowed = {'propext', 'Classical.choice', 'Quot.sound'}
                ok = (run.returncode == 0 and len(axioms) == 1 and
                      set(x.strip() for x in axioms[0].split(',')) <= allowed
                      and 'sorryAx' not in output)
                record = dict(index=k, accepted=ok, exit_code=run.returncode,
                    seconds=round(time.monotonic()-t, 3), checkpoint=CHECKPOINT,
                    source_sha256=sha(lean.read_bytes()), log_sha256=sha(log.read_bytes()),
                    generator_sha256=sha(Path(__file__).read_bytes()),
                    chunker_sha256=sha(Path(__file__).with_name('lean_chunk.py').read_bytes()))
                receipt.write_text(json.dumps(record, indent=2), encoding='utf-8')
                print(record, flush=True)
                if not ok:
                    raise ArithmeticError(f'kernel rejected {k}')

if __name__ == '__main__':
    main()
