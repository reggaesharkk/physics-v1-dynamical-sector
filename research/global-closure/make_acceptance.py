"""Assemble the machine-readable acceptance decisions (ACCEPTANCE.json) from the
committed logs and ledgers.  A decision is CLOSED only if its whole acceptance
contract is met by committed evidence."""
import json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))


def has(path, token):
    p = os.path.join(HERE, path)
    return os.path.exists(p) and token in open(p).read()


def load(name):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    L, LO = load('exclusion_ledger.json'), load('exclusion_outer_ledger.json')
    inner_ok = bool(L and L.get('accepted')) and has('logs/verify_ledger.log', 'LEDGER_ACCEPTED')
    outer_ok = bool(LO and LO.get('accepted')) and has('logs/verify_outer.log', 'OUTER_ACCEPTED')
    lean_ok = has('logs/lean_build.log', 'LEAN_BUILD_EXIT 0') and has('logs/lean_axioms.log', 'ledger_cover') \
        and not has('logs/lean_axioms.log', 'sorryAx')
    neg_ok = has('logs/negative_tests.log', 'NEGATIVE_TESTS_PASS')
    dec = {
        'baseline': {'parent': 'd6d672fd32aa11d2f6c3dc97193adb06de36b8ad', 'branch': 'research/global-dynamics-closure'},
        'target': {'E': '43/100', 'gain': '5292434/1000000'},
        'results': [
            dict(id='R1', statement='Krawczyk certificates of C_s and C_a in 1e-8 x 1e-10 eigenframe parallelograms; weak multipliers >1 and <1',
                 classification='COMPUTER-ASSISTED CERTIFIED' if has('logs/references.log', 'REFERENCES_PASS') else 'NOT EXECUTED',
                 evidence=['references.py', 'logs/references.log']),
            dict(id='R2', statement='Comparison-curve strips for zones A+, S-, S+, P- (3140 pieces)',
                 classification='COMPUTER-ASSISTED CERTIFIED' if inner_ok else 'OPEN', evidence=['cone.py', 'cone_results.jsonl', 'logs/cone_run.log']),
            dict(id='R3', statement='Lyapunov ball r = 3e-8 (Euclidean, adapted coordinates) at p contains no periodic orbit; covers p_y - 1.14e-8 < y < p_y on the ray',
                 classification='COMPUTER-ASSISTED CERTIFIED' if has('logs/lyapunov_ball.log', 'True') else 'NOT EXECUTED',
                 evidence=['lyapunov_ball.py', 'logs/lyapunov_ball.log']),
            dict(id='THM-A', statement='At e = 5292434/10^6 the only periodic orbits meeting the lower ray at y in [y_a*, p_y) are C_a and C_s; every other periodic orbit encloses C_a',
                 classification='COMPUTER-ASSISTED CERTIFIED' if inner_ok else 'OPEN',
                 evidence=['exclusion.py', 'exclusion_ledger.json', 'exclusion_results.jsonl.gz', 'logs/verify_ledger.log']),
            dict(id='COR-A1', statement='Dynamics on the closed disk of the attractor bounded by C_a: every orbit tends to p, C_s or C_a',
                 classification='COMPUTER-ASSISTED CERTIFIED' if inner_ok else 'CONDITIONAL', evidence=['THEORY.md section 6']),
            dict(id='THM-B', statement='No periodic orbit meets the lower ray at y in [y_a* - 0.07 + 1e-9, y_a*)',
                 classification='COMPUTER-ASSISTED CERTIFIED' if outer_ok else 'OPEN',
                 evidence=['cone_outer.py', 'cone_outer_results.jsonl', 'exclusion_outer.py', 'exclusion_outer_ledger.json', 'logs/verify_outer.log']),
            dict(id='COR-C', statement='Exactly two periodic orbits; omega-limit sets {p}, C_s, C_a; W^s(C_s) is the common basin boundary',
                 classification='CONDITIONAL', condition='no periodic orbit meets the lower ray at y < y_a* - 0.07', evidence=['THEORY.md section 8']),
            dict(id='LEAN-1', statement='Lean: cover_of_chainOK, chainOK_append, lo_lt_hi_of_chainOK (general list-tiling soundness over Nat)',
                 classification='KERNEL-VERIFIED' if lean_ok else 'NOT EXECUTED', evidence=['formal/Coverage.lean', 'logs/lean_axioms.log']),
            dict(id='LEAN-2', statement='Lean: ledger_chain / ledger_cover — the exported integer-scaled ledger tiles [y_a seed, 8] in order with admissible tags',
                 classification='KERNEL-VERIFIED' if lean_ok else 'NOT EXECUTED', evidence=['formal/Ledger.lean', 'formal/gen_ledger.py', 'logs/lean_build.log']),
            dict(id='NEG', statement='Corrupted bounds, parameters, signs, coverage, ordering, sources, manifest and Lean ledger are rejected',
                 classification='EXECUTED: PASS (verification test suite, not a mathematical result)' if neg_ok else 'NOT EXECUTED', evidence=['negative_tests.py', 'logs/negative_tests.log']),
        ],
        'obligations': [
            dict(id='O1', name='exact global periodic-orbit count at the target gain', status='OPEN',
                 closed_part='inside C_a and on [y_a*-0.07, y_a*)' if outer_ok else 'inside C_a',
                 remaining='periodic orbits crossing the lower ray at y < y_a* - 0.07 (they must enclose C_a)'),
            dict(id='O2', name='equilibrium uniqueness', status='CLOSED (baseline, global-dynamics.md)'),
            dict(id='O3', name='connected certified continuation fold -> target', status='OPEN',
                 remaining='certified gain measure < 1e-15 of the 1.8e-5 bistability range; no parametric certificate on this branch'),
            dict(id='O4', name='global attractor and basin classification', status='CONDITIONAL on O1',
                 closed_part='classification on the disk bounded by C_a'),
            dict(id='O5', name='CI coverage of existing certificates', status='CLOSED' if os.path.exists(os.path.join(HERE, '..', '..', '.github', 'workflows', 'global-closure.yml')) else 'OPEN'),
        ],
    }
    json.dump(dec, open(os.path.join(HERE, 'ACCEPTANCE.json'), 'w'), indent=1)
    print(json.dumps({r['id']: r['classification'] for r in dec['results']}))


if __name__ == '__main__':
    main()
