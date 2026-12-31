"""Verify exact source and kernel-log bindings for the concrete pilot proofs."""
import argparse
import json
from pathlib import Path

from generate_center_block22 import require, sha
from generate_real_batch27 import render
from run_center_blocks22 import roots

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--research', type=Path, required=True)
    a = p.parse_args()
    root = a.research.resolve()
    sens = root/'evidence/extensions/sensitivity'
    manifest = json.loads((sens/'real27-provenance.json').read_text(encoding='utf-8'))
    for name, expected in manifest['files_sha256'].items():
        require('/' not in name and '\\' not in name and sha((sens/name).read_bytes()) == expected, 'file '+name)
    for path, expected in manifest['input_receipts_sha256'].items():
        rel = Path(path)
        require(not rel.is_absolute() and '..' not in rel.parts and sha((root/rel).read_bytes()) == expected, 'input '+path)
    require((sens/'RealBind0130.lean').read_bytes() == render(130).encode(), 'generated binding')
    for stem, count in (('ConcreteCenter0000', 5), ('BindReal0134', 1), ('RealBind0130', 5)):
        report = json.loads((sens/(stem+'.json')).read_text(encoding='utf-8'))
        log = (sens/(stem+'.log')).read_bytes()
        require(report['status'] == 'accepted' and report['exit_code'] == 0 and
                report['source_sha256'] == sha((sens/(stem+'.lean')).read_bytes()) and
                report['log_sha256'] == sha(log) and report['toolchain']['git'] ==
                'eb6cafb7290e8bd5f2937522d8d804f58f02bafc' and report['mathlib_commit'] ==
                '56a005855ea17e0b0958f73ec801ae140b0a1679', 'report '+stem)
        verdict = roots(log.decode('utf-8').replace('\r\n', '\n'), count)
        if stem == 'BindReal0134':
            require(verdict == {'FloquetConcretePilot.certificate_0134':report['verdict']}, 'single root')
        else:
            require(verdict == report['verdicts'], 'root verdicts')
    print('VERIFIED_CONCRETE_PILOTS', 'first step, single row 0134, five-row batch 0130–0134')

if __name__ == '__main__':
    main()
