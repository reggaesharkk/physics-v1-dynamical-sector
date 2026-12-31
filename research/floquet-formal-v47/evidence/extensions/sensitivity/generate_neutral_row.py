"""Generate a real step certificate with the autonomous tangent identity."""
from pathlib import Path
from generate_closure_row import render as render_step, without_imports, require


def render(k, row_source, templates):
    templates = Path(templates)
    base = render_step(k, row_source, templates)
    old = without_imports((templates/'CanonicalStep0000.lean').read_text(encoding='utf-8')).replace('0000', f'{k:04d}')
    require(base.endswith(old), 'unexpected step template')
    neutral = without_imports((templates/'CanonicalNeutralStep0000.lean').read_text(encoding='utf-8'))
    neutral = neutral.replace('0000', f'{k:04d}')
    suffix = f'''
namespace FloquetBound.Row{k:04d}
open Set FloquetV45 FloquetBridge
open FloquetV45.Row{k:04d}
noncomputable section
def certified_step : StepCertificate X center expectedEnd expectedU nominalTime := by
  have hd : (0:ℝ) < nominalTime := by norm_num [nominalTime]
  have hh : Contains S h (nominalTime - 0) := by norm_num [Contains, S, h, nominalTime]
  let H := canonical_neutral_flow_step_certificate (a := 0) hd hh
  refine ⟨H.choose, ?_, H.choose_spec.2.1, ?_⟩
  · intro x hx
    obtain ⟨α, ha, hb, hf⟩ := H.choose_spec.1 x hx
    exact ⟨α, ha, hb.symm, fun t ht => (hf t ht).2⟩
  · intro x hx
    obtain ⟨A, hdA, hA, ht⟩ := H.choose_spec.2.2 x hx
    exact ⟨fun i j => A i j nominalTime, hdA, hA, ht⟩
#print axioms certified_step
end
end FloquetBound.Row{k:04d}
'''
    return 'import CertifiedSteps\n'+base[:-len(old)]+neutral+suffix


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--index', type=int, required=True)
    p.add_argument('--row', type=Path, required=True)
    p.add_argument('--templates', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    require(not a.out.exists(), 'output exists')
    a.out.write_text(render(a.index, a.row.read_text(encoding='utf-8'), a.templates),
                     encoding='utf-8', newline='\n')
