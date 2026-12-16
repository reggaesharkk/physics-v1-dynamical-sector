"""Split the existing real-step source at the signed integer-row module."""
from generate_closure_row import without_imports, require
from generate_neutral_row import render as render_original

STATEMENT = 'def certified_step : StepCertificate X center expectedEnd expectedU nominalTime'


def roots(k):
    return [f'FloquetV45.Row{k:04d}.pilot_{k}_pass', f'FloquetStepRows.checked_{k:04d}',
            f'FloquetInflatedRows.checked_{k:04d}'] + [f'FloquetBound.Row{k:04d}.'+n for n in
        ('variation', 'flow_variation', 'canonical_center_certificate',
         'canonical_neutral_flow_step_certificate', 'certified_step')]


def render(k, row, templates):
    require(0 <= k < 2400 and row.startswith('import FloquetCore\n'), 'row identity')
    original = render_original(k, row, templates)
    body = without_imports(row)
    require(original.count(body) == 1 and original.count(STATEMENT) == 1, 'source boundary')
    split = f'import Row{k:04d}\n' + original.replace(body, '', 1)
    marker = 'import InflatedInteger\n'
    require(split.count(marker) == 1, 'import boundary')
    split = split.replace(marker, marker+'set_option maxRecDepth 1000\nset_option maxHeartbeats 20000000\n', 1)
    split += f'\n#print axioms FloquetV45.Row{k:04d}.pilot_{k}_pass\n'
    require(split.count(STATEMENT) == 1, 'step statement')
    return split, original
