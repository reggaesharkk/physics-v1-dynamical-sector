"""Generate a namespaced Lean block from a signed affine shard."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

def render(shard, source):
    require(0 <= shard < 48, 'shard')
    tag = f'{shard*50:04d}'
    require(source.startswith('import AffineInteger\n') and source.count('namespace FloquetAffineRows\n') == 1 and
            source.count('end FloquetAffineRows') == 1, 'source layout')
    ns = 'FloquetAffineBlock'+tag
    text = source.replace('import AffineInteger\n', 'import PointCenters\nimport AffineInteger\n', 1)
    text = text.replace('FloquetAffineRows', ns)
    indices = range(shard*50, shard*50+50)
    lists = {prefix: '['+', '.join(f'{prefix}_{k:04d}' for k in indices)+']' for prefix in ('C','W','D','X','E','U')}
    last = shard*50+49
    cases = '\n'.join(f'  · exact checked_{k:04d}' for k in indices)
    text += f'''
namespace FloquetReturnData.Block{tag}
open FloquetBridge FloquetV45 {ns}
noncomputable section
set_option maxHeartbeats 20000000

def frames (i : ℕ) : LedgerFrame :=
  if i < 50 then ⟨({lists['C']} : List Vec)[i]?.getD [],
    ({lists['W']} : List Mat)[i]?.getD [], ({lists['D']} : List Vec)[i]?.getD []⟩
  else ⟨NC_{last:04d}, NW_{last:04d}, ND_{last:04d}⟩

def steps (i : ℕ) : LedgerStep :=
  ⟨({lists['X']} : List Vec)[i]?.getD [], ({lists['E']} : List Vec)[i]?.getD [],
    ({lists['U']} : List Mat)[i]?.getD []⟩

def centers (i : ℕ) : State := pointCenter (frames i).C

theorem offsets : sectionOffsets = {ns}.B := by
  have h : sectionRadius = {ns}.radius := by decide
  simp only [sectionOffsets, {ns}.B, h]

theorem checks : ∀ i < 50, frameCheck sectionOffsets (frames i) (steps i) (frames (i+1)) := by
  intro i hi
  rw [offsets]
  interval_cases i
{cases}

theorem center_checks : ∀ i < 50, CenterCheck (frames i).C (steps i).X := by
  intro i hi
  interval_cases i <;> decide +kernel

theorem center_rel : ∀ i < 50, VecRel (frames i).C (stateList (centers i)) := by
  intro i hi
  exact (center_check_sound (center_checks i hi)).1

theorem inside : ∀ i < 50, centers i ∈ stateBox (steps i).X := by
  intro i hi
  exact (center_check_sound (center_checks i hi)).2

theorem lengths : ∀ i < 50, (steps i).E.length = 3 := by
  intro i hi
  interval_cases i <;> rfl

#print axioms checks
#print axioms center_checks
#print axioms center_rel
#print axioms inside
#print axioms lengths
end
end FloquetReturnData.Block{tag}
'''
    return text

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--shard', type=int, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    require(re.fullmatch('[0-9a-f]{40}', a.commit) and 0 <= a.shard < 48, 'options')
    root = a.research.resolve()
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    require(head == a.commit, 'checkout commit')
    folder = root/'evidence/extensions/affine-campaign/shards'/f'{a.shard:02d}'
    name = f'Affine{a.shard*50:04d}.lean'
    signed = json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
    public = Ed25519PublicKey.from_public_bytes(base64.b64decode(
        json.loads((root/'policy.json').read_text(encoding='utf-8'))['public_key'], validate=True))
    public.verify(base64.b64decode(signed['signature'], validate=True), canonical(signed['payload']))
    v, b = signed['payload'], signed['payload']['binding']
    raw = (folder/name).read_bytes()
    require(v['status'] == 'accepted' and v['exit_code'] == 0 and b['shard'] == a.shard and
            b['source_sha256'] == sha(raw) and v['log_sha256'] == sha((folder/'lean.log').read_bytes()) and
            b['indices'] == [f'{k:04d}' for k in range(a.shard*50, a.shard*50+50)], 'signed shard')
    repo = Path(subprocess.check_output(['git', 'rev-parse', '--show-toplevel'], cwd=root, text=True).strip())
    tracked = subprocess.check_output(['git', 'show', a.commit+':research/floquet-formal-v47/'+
        f'evidence/extensions/affine-campaign/shards/{a.shard:02d}/'+name], cwd=repo)
    require(raw == tracked and not a.out.resolve().is_relative_to(root), 'source or output path')
    text = raw.decode('utf-8').replace('\r\n', '\n')
    statements = re.findall(r'(?m)^theorem checked_(\d{4}) : (.+) := by decide \+kernel$', text)
    require([k for k,_ in statements] == b['indices'] and sha(canonical(statements)) == b['statements_sha256'],
            'shard statements')
    result = render(a.shard, text).encode('utf-8')
    with a.out.open('xb') as f:
        f.write(result)
    print('GENERATED_CENTER_BLOCK', a.shard, sha(result))

if __name__ == '__main__':
    main()
