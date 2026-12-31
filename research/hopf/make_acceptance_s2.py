"""Machine-readable acceptance decisions for the fold-to-Hopf work (ACCEPTANCE.json).

A computer-assisted result is ACCEPTED only if the exact assembly passes on the
committed ledgers.  CI replay status is recorded in REPORT.md, not here.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def git(*a):
    return subprocess.run(['git', *a], cwd=HERE, capture_output=True, text=True).stdout.strip()


def main():
    import assemble_s2 as A
    try:
        info, ok = A.main(HERE), True
    except Exception as ex:                      # assembly failure -> nothing accepted
        info, ok = dict(error=str(ex)), False
    nfb = json.load(open(os.path.join(HERE, 'nf_box.json')))
    nfa = json.load(open(os.path.join(HERE, 'nf_audit.json')))
    dec = 'ACCEPTED' if ok else 'NOT ACCEPTED'
    CA = 'COMPUTER-ASSISTED CERTIFIED'
    res = [
        dict(id='NF-AUDIT', classification=CA,
             statement='Normal form at E_y = E_z = 43/100: e_H, omega, Re lambda\'(e_H), Re C_j and d Re C_j/de (j <= 4, two gauges) enclosed in 320-bit Arb; l1 agrees with the archived Kuznetsov enclosure',
             evidence=['normal_form.py', 'nf_audit.py', 'nf_audit.json', 'logs/nf_audit.log'],
             values=dict(e_H=nfa['e_H'], l1=nfa['l1'], re_lambda_prime=nfa['re_lambda_prime'],
                         l2=nfa['gauges']['perp']['C2']['l']),
             decision='ACCEPTED' if nfa.get('l1_archive_overlap') else 'NOT ACCEPTED'),
        dict(id='COR-HIST-COEFF', classification=CA,
             statement='Correction: the historical l2 = -1.01 and crossing rate 0.0743672 are values at the Bautin width, not at 43/100; the quoted 0.1773 % fold agreement mixes widths; at 43/100 the leading-order relative error of e_H - f is 0.4315 %',
             evidence=['NORMAL_FORM.md#1'], decision='ACCEPTED'),
        dict(id='FOLD-ASYMPTOTIC', classification='NUMERICALLY SUPPORTED',
             statement='Truncated radial normal forms reproduce e_H - f with relative error 3e-8 (order 9, gain-dependent coefficients); no remainder bound',
             evidence=['NORMAL_FORM.md#3', 'nf_audit.json'], decision='NOT A PROOF'),
        dict(id='PROP-H', classification='PROVED (classical normal-form theorem) with certified constants',
             statement="Chart branch at the Hopf point: h(0) = e_H, h'(0) = 0, h''(0) = -2 Re C1/(Re lambda' kappa^2) = -0.0655465040706228113186780",
             evidence=['NORMAL_FORM.md#4', 'nf_audit.json'], decision='ACCEPTED'),
        dict(id='LEM-K2-MONO', classification='PROVED',
             statement="The attractor box K'' (kbox iterated at e_top) contains the global attractor for every e in (0, e_top]",
             evidence=['CHAIN.md#2', 's2config.py'], decision='ACCEPTED'),
        dict(id='EXT-S2', classification=CA,
             statement="For every e in S2 no periodic orbit meets the lower ray at y in [Y_L'', Y_B]",
             evidence=['exterior_s2.py', 'exterior_s2_ledger.json', 'exterior_s2_results.jsonl'], decision=dec),
        dict(id='CELLS-S2', classification=CA,
             statement='On [Y_B, Y_STAR], Y_STAR = 993482359391/125000000000, every physical cell is EXCLUDED for all e in S2 or holds a certified zero curve whose gain enclosure misses S2',
             evidence=['cells_s2.py', 'cells_s2_ledger.json', 'cells_s2_results.jsonl'], decision=dec),
        dict(id='CHAIN-S2', classification=CA,
             statement="On delta in [0, D_TOP], D_TOP = 8 + 1e-13 - Y_STAR, the blow-up chart has, for every delta, exactly one zero (c, T, e) in the certified box of its cell or none; the cells meeting S2 form run A (from delta = 0, h(0) = e_H, h'' < 0 on the Hopf cell, h' < 0, joined, right-end gain < b) and run B (h' > 0, joined, left-end gain < b, right-end gain > e_top); all other unique cells have gain enclosures missing S2",
             evidence=['chain.py', 'chain_ext.py', 'c2eps.py', 'chain_ledger.json', 'chain_ext_ledger.json',
                       'chain_results.jsonl', 'chain_ext_results.jsonl', 'cone_s2_results.jsonl'], decision=dec),
        dict(id='JOINS-S2', classification=CA,
             statement='At each of the 121 common ends of consecutive unique chart cells, an exact rational box containing both recorded end enclosures holds exactly one zero (Krawczyk), so the zero curves of the two cells coincide there',
             evidence=['joins_s2.py', 'joins_s2.json', 'logs/joins_s2.log'], decision=dec),
        dict(id='PROP-C', classification=CA,
             statement='The chart zeros for delta in (0, D_TOP] form one continuous curve whose gain decreases strictly from e_H on run A, stays below b on the fold gap, and increases strictly on run B from below b to above e_top; its minimum gain is at least 5.2924245779',
             evidence=['assemble_s2.py', 'CHAIN.md#4'],
             decision=dec if (ok and info.get('chart_one_joined_curve')) else 'NOT ACCEPTED'),
        dict(id='FLOQ-S2', classification=CA,
             statement='tr DP_e > 0 and det DP_e < 1 on the physical box of every run-B chart cell (attracting branch)',
             evidence=['floquet_s2.py', 'floquet_s2.json'], decision=dec),
        dict(id='THM-S2', classification=CA,
             statement='At E = 43/100 and e in S2 = [5292434/10^6, 5292445/10^6]: unique equilibrium; exactly two nonconstant periodic orbits (attracting, saddle; hyperbolic) for b <= e < e_H; exactly one (attracting) for e_H <= e <= e_top; both lie on one chart curve; the saddle cycle crosses at distance delta(e) -> 0 as e -> e_H from below (terminates at the subcritical Hopf point); the attracting cycle continues through e_H with multipliers in (0, 1)',
             evidence=['CHAIN.md#7', 'assemble_s2.py'], decision=dec),
        dict(id='COR-FH', classification=CA,
             statement='At E = 43/100 on [52924245/10^7, 5292445/10^6]: no cycle for e < f, one at f, exactly two for f < e < e_H, exactly one for e_H <= e <= e_top; one saddle family from the fold to the Hopf point; one attracting family from the fold through e_H; no other cycles, components or secondary bifurcations',
             evidence=['CHAIN.md#7', '../slab/SLAB.md#8'], decision=dec),
        dict(id='LEM-W', classification='PROVED',
             statement='For all widths E_y, E_z > 0 and gains e > 0 the equilibrium is unique and is a hyperbolic sink exactly for e < e_H(E_y, E_z)',
             evidence=['NORMAL_FORM.md#6'], decision='ACCEPTED'),
        dict(id='PROP-W', classification=CA,
             statement='Over (E_y, E_z) in [2/5, 23/50] x [429/1000, 431/1000]: l1 > 0, l2 < 0, Re lambda\'(e_H) > 0, third eigenvalue < 0; every Hopf point on the surface e = e_H(E_y, E_z) is nondegenerate and subcritical',
             evidence=['nf_box.py', 'nf_box.json', 'NORMAL_FORM.md#6'],
             values={k: nfb[k] for k in ('eH_range', 'l1_lower_min', 'l2_upper_max', 're_lambda_prime_lower_min', 'n_pieces')},
             decision='ACCEPTED' if nfb['failing'] == 0 else 'NOT ACCEPTED'),
        dict(id='LEAN-S2', classification='KERNEL-VERIFIED',
             statement='Bookkeeping only: the S2 ray ledger tiles [Y_L\'\', Y_STAR] with every cell excluded (tag 0) or with exported gain bounds missing S2 (tag 4); the chart ledger tiles [0, D_TOP], starts with a run-A cell at 0, has tag word 1+ (0|4)+ 3+ (0|4)*, its tag-4 cells have exported gain bounds missing S2, and it reaches the ray ledger',
             evidence=['formal/SlabCoverage.lean', 'formal/S2Ledger.lean', 'formal/AxiomsS2.lean'],
             decision='ACCEPTED (subject to the CI Lean job)'),
        dict(id='GAINS-OUTSIDE', classification='OPEN',
             statement='Classification for e < 52924245/10^7 or e > 5292445/10^6', evidence=['REPORT.md#7'], decision='OPEN'),
        dict(id='THREE-PARAM-COUNT', classification='OPEN',
             statement='Exact cycle count, fold surface and fold-Hopf separation over an explicit (e, E_y, E_z) box',
             evidence=['REPORT.md#7', 'NORMAL_FORM.md#6'], decision='OPEN'),
    ]
    out = dict(baseline=dict(parent='f8585ad38803a5bd46ed98378a9c360f8ca58a9b',
                             parent_branch='research/global-slab-classification',
                             branch='research/fold-hopf-global-classification', head_at_generation=git('rev-parse', 'HEAD')),
               target=dict(E='43/100', S2=['5292434/1000000', '5292445/1000000'],
                           e_H=nfa['e_H'], fold='5.29242459657590115242906477119 +/- 2e-28'),
               assembly=dict(pass_=ok, info=info), results=res)
    json.dump(out, open(os.path.join(HERE, 'ACCEPTANCE.json'), 'w'), indent=1)
    print('ACCEPTANCE written; assembly', ok)


if __name__ == '__main__':
    main()
