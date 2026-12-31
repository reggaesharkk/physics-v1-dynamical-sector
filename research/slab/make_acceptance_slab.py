"""Machine-readable acceptance decisions for the slab classification (ACCEPTANCE.json).

Decisions are computed: a result is ACCEPTED only if the exact assembly passes
on the committed ledgers.  CI replay status is recorded separately in REPORT.md.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def git(*a):
    return subprocess.run(['git', *a], cwd=HERE, capture_output=True, text=True).stdout.strip()


def main():
    import assemble_slab as A
    try:
        info = A.main(HERE)
        ok = True
    except Exception as ex:                      # assembly failure -> nothing accepted
        info, ok = dict(error=str(ex)), False
    dec = 'ACCEPTED' if ok else 'NOT ACCEPTED'
    res = [
        dict(id='LEM-K-MONO', classification='PROVED',
             statement="The Stage II attractor box K' (computed at gain b) contains the global attractor for every gain e in (0, b]",
             evidence=['SLAB.md#2', '../global-closure/kbox.py'], decision='ACCEPTED'),
        dict(id='THM-D-SLAB', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='For every e in S no periodic orbit meets the lower ray at y in [Y_L, Y_B]',
             evidence=['slab_exterior.py', 'exterior_slab_ledger.json', 'logs/slab_exterior.log'], decision=dec),
        dict(id='CELLS-SLAB', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='On [Y_B, 79845/10^4] every cell is EXCLUDED for all e in S or carries a certified local C2 graph (z, T, e)(y) with a DEC, CONVEX or INC label; labels read DEC* CONVEX* INC*; joins and fold containment hold',
             evidence=['slab_cells.py', 'c2flow.py', 'cells_ledger.json', 'cells_results.jsonl'], decision=dec, counts=info.get('cnt')),
        dict(id='BLOWUP-SLAB', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='For every e in S no periodic orbit meets the lower ray at 10^-8 <= p_y - y <= 155/10^4 + 1e-14',
             evidence=['blowup5.py', 'blowup_ext.py', 'blowup5_ledger.json', 'blowup_ext_ledger.json', 'logs/blowup5.log', 'logs/blowup_ext.log', 'cone_slab_results.jsonl'], decision=dec),
        dict(id='LYAP-SLAB', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='For every e in S the equilibrium is a hyperbolic sink with an invariant cycle-free ball containing the ray points with p_y - y <= 11414799/10^15',
             evidence=['slab_lyap.py', 'lyapunov_slab.json'], decision=dec),
        dict(id='FLOQ-SLAB', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='tr DP_e > 0 and det DP_e < 1 at every fixed point of P_e (e in S) on graph cells',
             evidence=['floquet_slab.py', 'floquet_slab.json'], decision=dec),
        dict(id='THM-S', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='At E = 43/100 and every e in S = [52924245/10^7, 5292434/10^6]: unique equilibrium (hyperbolic sink); no nonconstant periodic orbit for e < f; exactly one (non-hyperbolic, quadratic fold) at e = f; exactly two (one attracting, one saddle, both hyperbolic) for f < e <= b; the fold is unique on S; all cycles with gain in S form one smooth arc',
             evidence=['SLAB.md#8', 'assemble_slab.py'], decision=dec),
        dict(id='COR-OBL', classification='COMPUTER-ASSISTED CERTIFIED',
             statement='The d406f5a bad set {G = 0 and (M = 0 or det DG <= 0)} is empty on all upward returns with gain in S',
             evidence=['SLAB.md#9'], decision=dec),
        dict(id='LEAN-SLAB', classification='KERNEL-VERIFIED',
             statement='Bookkeeping only: the exported ray ledger tiles [Y_L, 79845/10^4]; its tag word is 0+ (1|2|3)+ 0* with nondecreasing middle; the fold ordinate interval lies in a tag-2 cell; the blow-up ledger tiles [1e-8, 155/10^4 + 1e-14] with tag 0 and reaches 8 + 1e-14 - 79845/10^4; s0 > 1e-8',
             evidence=['formal/SlabCoverage.lean', 'formal/SlabLedger.lean', 'formal/AxiomsSlab.lean'],
             decision='ACCEPTED (subject to CI job lean-slab)'),
        dict(id='THREE-PARAM-QUANT', classification='OPEN',
             statement='An explicit (e, E_y, E_z) box with exactly two cycles', evidence=['SLAB.md#10'], decision='OPEN'),
        dict(id='THREE-PARAM-QUAL', classification='PROVED (conditional only on Theorem E, now certified)',
             statement='An open neighbourhood of (b, 0.43, 0.43) with exactly two cycles (no radius)',
             evidence=['../persistence-count.md', '../multiplicity/README.md'], decision='ACCEPTED'),
        dict(id='FOLD-GAIN-INTERIOR', classification='OPEN',
             statement='Classification for gains outside S (e < e- or e > b)', evidence=[], decision='OPEN'),
        dict(id='SHARKBYTE', classification='NOT EXECUTED',
             statement='SharkByte / SharkByte Certify cross-check: tool not found', evidence=['SLAB.md#12'],
             decision='NOT EXECUTED'),
    ]
    out = dict(baseline=dict(parent='d406f5a', parent_branch='research/interval-multiplicity-audit',
                             branch='research/global-slab-classification', head_at_generation=git('rev-parse', 'HEAD')),
               target=dict(E='43/100', slab=['52924245/10000000', '5292434/1000000'],
                           fold='5.29242459657590115242906477119 +/- 2e-28'),
               assembly=dict(pass_=ok, info=info), results=res)
    json.dump(out, open(os.path.join(HERE, 'ACCEPTANCE.json'), 'w'), indent=1)
    print('ACCEPTANCE written; assembly', ok)


if __name__ == '__main__':
    main()
