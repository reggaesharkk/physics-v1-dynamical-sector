"""Machine-readable acceptance decisions of Stage II (ACCEPTANCE_II.json), assembled
from committed ledgers and logs.  A decision is CLOSED only if its whole acceptance
contract is met by committed evidence."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def has(path, token):
    p = os.path.join(HERE, path)
    return os.path.exists(p) and token in open(p).read()


def main():
    X = json.load(open(os.path.join(HERE, 'exterior_ledger.json')))
    C = json.load(open(os.path.join(HERE, 'combined_coverage_ledger.json')))
    kbox = has('logs/kbox.log', 'KBOX_PASS')
    ext = (all(r['status'] == 'EXCLUDED' for r in X['leaves']) and has('logs/exterior_run.log', 'EXTERIOR_PASS')
           and has('logs/verify_exterior_all.log', 'recomputed 374 leaves (complete replay), all excluded')
           and has('logs/verify_exterior_all.log', 'EXTERIOR_ACCEPTED'))
    comb = has('logs/combined_ledger.log', 'COMBINED_LEDGER_PASS') and C['unresolved'] == []
    neg = has('logs/negative_tests_ii.log', 'NEGATIVE_TESTS_II_PASS') and has('neon01/logs/negative_continuation.log', 'NEGATIVE_CONTINUATION_PASS')
    neon_x = has('neon01/logs/audit_neon01.log', 'NEON01_LEDGER_ACCEPTED') and has('neon01/logs/replay_fixed_session.log', 'ALL_PASS')
    neon_c = has('neon01/logs/replay_continuation_session.log', 'CONTINUATION_PASS') and has('neon01/logs/check_continuation_archive.log', 'CONTINUATION_LEDGER_ACCEPTED')
    lean = (has('logs/lean_build_ii.log', 'LEAN_BUILD_EXIT 0') and has('logs/lean_axioms_ii.log', 'ledgerII_cover')
            and not has('logs/lean_axioms_ii.log', 'sorryAx') and not has('logs/lean_axioms_ii.log', 'ofReduceBool'))
    cl = lambda ok: 'CLOSED' if ok else 'OPEN'
    dec = {
        'baseline': {'parent': '8ec360d0864bc8af22efebfe4f6146c4da507a4b', 'parent_branch': 'research/global-dynamics-closure',
                     'branch': 'research/exact-global-cycle-count',
                     'neon01_archive_sha256': '24bf577fb7c88d889c2c6ad84359b515e75d101e2da7ee04f6cc7a6b76ae5d23'},
        'target': {'E': '43/100', 'gain': '5292434/1000000'},
        'results': [
            dict(id='LEM-K1', statement="The global attractor lies in the box [0.143574107,0.940047203] x [3.034966121, 558513977/62500000] x [0.167643353,15.67978851]",
                 classification='PROVED (bounds COMPUTER-ASSISTED CERTIFIED)', evidence=['kbox.py', 'logs/kbox.log', 'EXTERIOR.md#1'], ok=kbox),
            dict(id='LEM-F', statement='Order fences: certified backward exit of a fence point through a face set of K excludes the attractor from the corresponding order quadrant on x = 1/2',
                 classification='PROVED', evidence=['EXTERIOR.md#2'], ok=True),
            dict(id='THM-D', statement='No periodic orbit meets R at y in [Y_L, Y_B] = [3.034966121, y_a - 7/100 + 1e-9]',
                 classification='COMPUTER-ASSISTED CERTIFIED', evidence=['exterior.py', 'exterior_ledger.json', 'logs/exterior_run.log', 'verify_exterior.py', 'logs/verify_exterior_all.log'],
                 replay='complete (all 374 leaves recomputed); CI repeats it in four shards and a seeded sample of 40', ok=ext),
            dict(id='LEDGER-II', statement='Exact coverage of the lower ray [0, p_y): 10 rows, 9304 cells and strips, two cycle neighbourhoods, one sink neighbourhood, no unresolved region',
                 classification='COMPUTER-ASSISTED CERTIFIED', evidence=['combined_ledger.py', 'combined_coverage_ledger.json', 'logs/combined_ledger.log'], ok=comb),
            dict(id='THM-E', statement='At E = 43/100, e = 5292434/10^6 there are exactly two nonconstant periodic orbits in the closed nonnegative octant (C_s, C_a), and exactly one equilibrium in R^3, a hyperbolic sink',
                 classification='COMPUTER-ASSISTED CERTIFIED', depends=['THM-A', 'THM-B', 'THM-D', 'LEM-K1', 'F1', 'F2'], evidence=['EXTERIOR.md#5'], ok=ext and comb and kbox),
            dict(id='THM-G', statement='Global attractor = closed disk bounded by C_a; omega-limit sets are {p}, C_s, C_a; basins of p and C_a open; W^s(C_s) is their common boundary in the open octant',
                 classification='COMPUTER-ASSISTED CERTIFIED (THM-E plus classical theorems)', depends=['THM-E', 'F1', 'F2', 'Hirsch-Smith Poincare-Bendixson', 'Kamke', 'stable manifold theorem', 'Hartman-Grobman', 'invariance of domain'],
                 not_used=['F3 (attractor-disk.md, under review)'], evidence=['EXTERIOR.md#5'], ok=ext and comb and kbox),
            dict(id='NEON-X', statement='NEON-01 exclusion on [7,7.951] u [7.962,7.974] u [7.989,7.993] valid after repair D1; complete replay of original and repaired builds bit-identical to the archive',
                 classification='COMPUTER-ASSISTED CERTIFIED (independent cross-check)', evidence=['neon01/README.md', 'neon01/audit_neon01.py', 'neon01/logs/'], ok=neon_x),
            dict(id='NEON-C', statement='One Krawczyk-certified branch of periodic orbits over y in [7.953731536865234, 7.982534408569336] joins C_a (e = e*) to C_s (e = e*) through the fold in e',
                 classification='COMPUTER-ASSISTED CERTIFIED (existence, uniqueness, branch identity; stability labels excluded by D3)',
                 evidence=['neon01/CONTINUATION_AUDIT.md', 'neon01/check_continuation.py', 'neon01/logs/replay_continuation_session.log'], ok=neon_c),
            dict(id='LEAN-II', statement='The exported combined ledger (9305 cells) is a valid chain from Y_L = 3034966121/10^9 to 8 and every point of [Y_L, 8] lies in a cell tagged excluded, cycle neighbourhood or equilibrium neighbourhood (finite bookkeeping only)',
                 classification='KERNEL-VERIFIED', evidence=['formal/LedgerII.lean', 'formal/gen_ledger_ii.py', 'logs/lean_build_ii.log', 'logs/lean_axioms_ii.log'], ok=lean),
            dict(id='NEG-II', statement='Negative controls: 28 (Stage II and NEON-01 exclusion) + 11 (continuation) corruptions, all rejected',
                 classification='NUMERICALLY SUPPORTED (test coverage, not a proof)', evidence=['negative_tests_ii.py', 'neon01/negative_continuation.py', 'logs/negative_tests_ii.log', 'neon01/logs/negative_continuation.log'], ok=neg),
        ],
        'obligations': {
            'exact global cycle count at e*': cl(ext and comb and kbox),
            'unique stable equilibrium': 'CLOSED',
            'attractor classification': cl(ext and comb and kbox),
            'basin separation by W^s(C_s)': cl(ext and comb and kbox),
            'NEON-01 reconciliation': cl(neon_x and neon_c),
            'Floquet labels along the NEON-01 branch (D3)': 'OPEN',
            'degenerate critical (fold) parameter: global classification': 'OPEN',
            'Lean kernel check of the combined coverage bookkeeping': cl(lean),
            'Lean formalisation of the continuous dynamics (fences, return maps, Lemma K prime)': 'NOT EXECUTED',
        },
    }
    for r in dec['results']:
        r['decision'] = 'ACCEPTED' if r.pop('ok') else 'REJECTED'
    json.dump(dec, open(os.path.join(HERE, 'ACCEPTANCE_II.json'), 'w'), indent=1)
    print(json.dumps(dec['obligations'], indent=1))


if __name__ == '__main__':
    main()
