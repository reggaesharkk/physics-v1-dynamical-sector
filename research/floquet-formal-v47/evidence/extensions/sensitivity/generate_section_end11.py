"""Extract the terminal mathematical literals from the private pinned archive.

Only the terminal row is used. This does not replay the integration.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

CHECKPOINT = 'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018'
NESTED = '1e5c4fcde46be4a11a0916bf1c25665deec29db8e5ad760929d86033a432336e'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def literal(v, depth):
    if depth == 0:
        require(isinstance(v, list) and len(v) == 2 and all(type(x) is int for x in v)
                and v[0] <= v[1], 'interval')
        return f'({v[0]}, {v[1]})'
    require(isinstance(v, list) and len(v) == 3, 'vector or matrix')
    return '['+', '.join(literal(x, depth-1) for x in v)+']'


def render(checkpoint):
    raw = checkpoint.read_bytes()
    require(sha(raw) == CHECKPOINT, 'checkpoint hash')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        nested = z.read('FLOQUET_EXACT_V37.zip')
    require(sha(nested) == NESTED, 'nested archive hash')
    with zipfile.ZipFile(io.BytesIO(nested)) as z:
        data = json.loads(z.read('full.json'))
    require(data['bits'] == 192 and data['nominal_steps'] == 2400 and
            len(data['records']) == 2400, 'configuration')
    row = data['records'][-1]
    require(row['k'] == 2399 and data['radius'][1] == (1 << 192)//10**10+1, 'terminal row')
    digest = sha(json.dumps(row, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode())
    return f'''import SectionFloquet

/-! Terminal literals extracted from the authenticated V37 ledger.
    Terminal input SHA-256 {digest}. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45
noncomputable section

def archiveTerminalC : Vec := {literal(row['next_center'], 1)}
def archiveTerminalW : Mat := {literal(row['next_W'], 2)}
def archiveTerminalD : Vec := {literal(row['next_dx'], 1)}

theorem archive_terminal_endpoint : endBox = va
    (va archiveTerminalC (FloquetAffine.mv archiveTerminalW sectionOffsets)) archiveTerminalD := by
  decide +kernel

theorem archive_terminal_center : centerEndBox = va archiveTerminalC archiveTerminalD := by
  decide +kernel

theorem archive_terminal_matrix : archiveTerminalW = finalW := by
  decide +kernel

theorem archive_terminal_bind (C D : ℕ → Vec) (W : ℕ → Mat)
    (hc : C 2400 = archiveTerminalC) (hd : D 2400 = archiveTerminalD)
    (hw : W 2400 = archiveTerminalW) :
    endBox = va (va (C 2400) (FloquetAffine.mv (W 2400) sectionOffsets)) (D 2400) ∧
    centerEndBox = va (C 2400) (D 2400) ∧ W 2400 = finalW := by
  rw [hc, hd, hw]
  exact ⟨archive_terminal_endpoint, archive_terminal_center, archive_terminal_matrix⟩

#print axioms archive_terminal_endpoint
#print axioms archive_terminal_center
#print axioms archive_terminal_matrix
#print axioms archive_terminal_bind
end
end FloquetReturnData
'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', type=Path, required=True)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    raw = render(a.checkpoint).encode('utf-8')
    if a.check:
        require(a.source.read_bytes() == raw, 'terminal source differs')
    else:
        with a.source.open('xb') as out:
            out.write(raw)
    print('TERMINAL_SOURCE_SHA256', sha(raw))


if __name__ == '__main__':
    main()
