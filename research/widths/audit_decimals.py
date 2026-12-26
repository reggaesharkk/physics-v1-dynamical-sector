"""Outward-rounding audit of the decimal bounds quoted in the documents.

For every exact rational end of a certified enclosure (assembly.json,
derived.json, union/*.json), the lower end must be quoted rounded down and the upper end
rounded up.  For each end and each number of decimals 6..13, the inward
rounding (up for a lower end, down for an upper end) is searched for in
WIDTHS.md, REPORT.md and README.md; it is reported where it differs from the
outward rounding and occurs in a document.  The same is done for the margin
diagnostics of margins.json (lower bounds rounded down, upper bounds up).
Values quoted after "≈" are floating-point survey values and are skipped, and
so are the reviewed quotations of ALLOW.  Usage: python audit_decimals.py
(--fix replaces each inward quotation by the outward rounding with the same
number of digits)."""
import glob, json, os, re, sys
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext
getcontext().prec = 80
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = {n: open(os.path.join(HERE, n)).read() for n in ('WIDTHS.md', 'REPORT.md', 'README.md')}


def dec(q):
    return Decimal(q.numerator) / Decimal(q.denominator)


def sci(q, digits, mode):
    """mantissa string of q in scientific form with `digits` significant digits"""
    d = dec(q)
    e = d.adjusted()
    m = (d / Decimal(10) ** e).quantize(Decimal(1).scaleb(-(digits - 1)), rounding=mode)
    return str(m), e


def ends():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'box_B*', 'assembly.json'))):
        a = json.load(open(f))
        t = os.path.basename(os.path.dirname(f))
        out += [(t + ' kappa_F', Fr(a['kappa_F'][0]), 'lo'), (t + ' kappa_F', Fr(a['kappa_F'][1]), 'hi'),
                (t + ' dkappa_F', Fr(a['dkappaF_dEz'][0]), 'lo'), (t + ' dkappa_F', Fr(a['dkappaF_dEz'][1]), 'hi'),
                (t + ' sep_kappa', Fr(a['sep_kappa_lower']), 'lo'), (t + ' sep_kappa', Fr(a['sep_kappa_upper']), 'hi')]
    for f in sorted(glob.glob(os.path.join(HERE, 'box_B*', 'derived.json'))):
        d = json.load(open(f))
        t = os.path.basename(os.path.dirname(f))
        # (sep_kappa of derived.json is a 12-digit outward copy of the exact
        # assembly.json bound, which is the one quoted)
        pairs = [(k, d[k]) for k in ('e_F', 'e_H', 'sep_e', 'de_F_dEz', 'de_H_dEz', 'dsep_e_dEz')
                 if k in d]
        if 'e_slab_at_Ez' in d:
            pairs += [('e_slab_lower_end', d['e_slab_at_Ez']['lower_end']),
                      ('e_slab_upper_end', d['e_slab_at_Ez']['upper_end'])]
        for k, v in pairs:
            out += [(t + ' ' + k, Fr(Decimal(v[0])), 'lo'), (t + ' ' + k, Fr(Decimal(v[1])), 'hi')]
    for f in sorted(glob.glob(os.path.join(HERE, 'union', 'union_*.json'))):
        u = json.load(open(f))
        t = os.path.basename(f)[6:-5]
        for k in ('e_F', 'sep_e'):
            if k in u:
                out += [(t + ' ' + k, Fr(Decimal(u[k][0])), 'lo'), (t + ' ' + k, Fr(Decimal(u[k][1])), 'hi')]
        for k in ('kappa_F', 'sep_kappa', 'dkappaF_dEz'):
            out += [(t + ' ' + k, Fr(u[k][0]), 'lo'), (t + ' ' + k, Fr(u[k][1]), 'hi')]
        for fc in u['faces']:
            k = fc['kappa_F_at_face']
            out += [(t + ' face ' + fc['E_z'], Fr(k[0]), 'lo'), (t + ' face ' + fc['E_z'], Fr(k[1]), 'hi')]
    return out


# margins.json (floating-point diagnostics of the certified bounds, read as exact
# values here): 'lo' = the document may only quote a lower bound (rounded down),
# 'hi' = an upper bound (rounded up)
MARGIN_SIDES = dict(dec_slope_max='hi', concave_h2_max='hi', inc_slope_min='lo', convex_h2_min='lo',
                    run_end_gain_minus_K_TOP='lo', fold_minus_K_LO='lo', detB_min='lo',
                    floquet_tr_min='lo', floquet_det_max='hi', outside_gain_min='lo',
                    outside_gain_minus_K_TOP='lo')
# the assembly re-derivations of the label inequalities (margins.json
# 'assembly_*', FAILED.md W20) are checked against their table in WIDTHS.md
# section 7t by table_7t(), not by the coincidence scan
ASSEMBLY_SIDES = dict(assembly_dec_slope_max='hi', assembly_inc_slope_min='lo',
                      assembly_convex_h2_min='lo', assembly_concave_h2_max='hi')
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'


def signed_candidates(q, mode_in, mode_out):
    """inward roundings of q (fixed point, 3-13 decimals; scientific, 2-12 digits)
    that differ from the outward rounding, as quoted in the documents"""
    d, out = dec(q), []
    sign = '−' if d < 0 else ''
    for n in range(3, 14):
        a = d.quantize(Decimal(1).scaleb(-n), rounding=mode_in)
        b = d.quantize(Decimal(1).scaleb(-n), rounding=mode_out)
        if a != b:
            out.append((sign + str(abs(a)), sign + str(abs(b))))
    if d != 0:
        e = abs(d).adjusted()
        for n in range(2, 13):
            a = (d / Decimal(10) ** e).quantize(Decimal(1).scaleb(-(n - 1)), rounding=mode_in)
            b = (d / Decimal(10) ** e).quantize(Decimal(1).scaleb(-(n - 1)), rounding=mode_out)
            if a != b and e < 0:
                ex = '·10⁻' + ''.join(SUP[int(c)] for c in str(-e))
                out.append((sign + str(abs(a)) + ex, sign + str(abs(b)) + ex))
    return out


def margin_ends():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, 'box_B*', 'margins.json'))):
        m = json.load(open(f))
        t = os.path.basename(os.path.dirname(f))
        for k, side in MARGIN_SIDES.items():
            if m.get(k) is not None:
                out.append((t + ' ' + k, Fr(m[k]), side))
        if m.get('hopf_cell_h2'):
            out += [(t + ' hopf_cell_h2', Fr(m['hopf_cell_h2'][0]), 'lo'),
                    (t + ' hopf_cell_h2', Fr(m['hopf_cell_h2'][1]), 'hi')]
    return out


# Reviewed quotations that match an inward rounding of some other box's value
# but are correct for the box or table they belong to: (document, phrase that
# contains the quotation).
ALLOW = [
    ('REPORT.md', 'K_LO + 3.0·10⁻⁷; det B̃ ≥ 0.2624'),           # B1, det B min 0.262498
    ('REPORT.md', 'h″ ∈ [−0.0716, −0.0337] on the Hopf cell'),   # B3, [-0.071590, -0.033732]
    ('REPORT.md', 'e.g. det B̃ ≥ 0.2625 against'),                # the earlier inward value, quoted as such
    ('REPORT.md', 'det B̃ ≥ 0.26267; tr DP ≥ 0.6618'),            # B4, 0.2626705
    ('REPORT.md', 'det B̃ ≥ 0.26236; tr DP ≥ 0.7288'),            # B8, 0.2623640
    ('WIDTHS.md', 'cell (min 0.2624)'),                          # B1
    ('WIDTHS.md', '(det B̃ ≥ 0.2623; tr DP ≥ 0.7288'),            # B8
    ('WIDTHS.md', '(det B̃ ≥ 0.2623; tr DP ≥ 0.7350'),            # B9
    ('WIDTHS.md', 'Stability as in W1 (det B̃ ≥ 0.2623;'),        # B10, 0.2623176
    ('WIDTHS.md', '| 0.4295 | 0.04210 | 3.637·10⁻⁵ | 3.707·10⁻⁵ |'),   # floating-point survey table
    ('WIDTHS.md', '| 0.4301 | 0.03288 | 1.429·10⁻⁵ | 1.456·10⁻⁵ |'),   # floating-point survey table
    ('REPORT.md', 'INC slope ≥ 5.91·10⁻⁶; h″ ≥ 0.0609'),          # B9 curvature 0.060941
    ('WIDTHS.md', 'curvature is h″ ≥ 0.0609'),                   # B9
    ('WIDTHS.md', '= [0.043, 0.04925]'),                         # B11 fold scale 43/1000 (exact)
    ('REPORT.md', '5.1923105596 = K_TOP + 1.59·10⁻⁷'),           # B10, 1.5961e-7
    ('WIDTHS.md', 'the OUTSIDE gains are ≥ K_TOP + 1.59·10⁻⁷'),   # B10
    ('WIDTHS.md', 'CONCAVE cells (B2:\n−0.0130)'),                 # B2 curvature -0.0130350
    ('REPORT.md', 'det B̃ ≥ 0.26235; tr DP ≥ 0.7350'),            # B9, 0.2623510
    ('REPORT.md', 'slope ≤ −4.00·10⁻⁶; CONCAVE h″ ≤ −0.0642'),   # B10 curvature -0.0642998
    ('WIDTHS.md', 'sup h″ ≤ −0.0642 on the CONCAVE cells'),      # B10
    ('REPORT.md', 'slope ≤ −2.84·10⁻⁶; CONCAVE h″ ≤ −0.0129'),   # B2 curvature -0.0130350
    ('WIDTHS.md', 'INC slope ≥ 5.91·10⁻⁶. At ρ ≈ 0.12'),         # B9, 5.914e-6
    ('WIDTHS.md', '[51923/10⁴, 1622597/312500] = [5.1923, 5.1923104]'),   # B13 slab end (exact)
    ('WIDTHS.md', 'where K_LO = 5.1923 for'),                    # B13 slab end (exact)
    ('WIDTHS.md', 'fold (δ ∈ [0.0203, 0.025], down to width'),   # B13 chart cells, not a bound
    ('REPORT.md', 'κ ∈ [5.1923, 5.1923104]'),                    # B13 slab (exact)
    ('REPORT.md', '= [5.1923, 5.1923104], default chart top'),   # B13 slab (exact)
    ('REPORT.md', 'det B̃ ≥ 0.26267; tr DP ≥ 0.6181'),            # B13, 0.2626751
    ('README.md', '**Theorem W13**:\n[5.1923, 5.1923104]'),      # B13 slab (exact)
    ('REPORT.md', 'fold value ≥ K_LO + 3.92·10⁻⁶'),              # B11, 3.9218e-6
    ('WIDTHS.md', 'the fold lies 3.92·10⁻⁶ above'),              # B11
    ('WIDTHS.md', '[2596151/500000, 1622597/312500] = [5.192302, 5.1923104]'),   # B14 slab end (exact)
    ('WIDTHS.md', 'where K_LO = 5.192302'),                      # B14 slab end (exact)
    ('WIDTHS.md', 'one cell, [0.0247659, 0.025], was first'),    # B14 chart cell (exact ends)
    ('REPORT.md', 'and κ ∈ [5.192302, 5.1923104]; κ_H'),         # B14 slab (exact)
    ('REPORT.md', '=\n[5.192302, 5.1923104], default chart top'), # B14 slab (exact)
    ('REPORT.md', 'cell [0.0247659, 0.025] (`FAILED.md` W20)'),  # B14 chart cell (exact ends)
    ('README.md', '**Theorem W14**:\n[5.192302, 5.1923104]'),
    # B16 = [10769/25000, 21541/50000]: values that coincide with bounds of other boxes
    ('WIDTHS.md', 'the run ends with h − K_TOP ≥ 1.69·10⁻⁶'),       # B3 run end 1.6919e-6, not a B16 bound
    ('REPORT.md', 'run-end gain ≥ K_TOP + 1.69·10⁻⁶'),             # B3 run end, not a B16 bound
    ('WIDTHS.md', 'past the CONCAVE cells (δ ∈ [0.0004,'),          # cell position in B15, not a margin
    ('WIDTHS.md', 'the OUTSIDE gains are ≥ K_TOP + 2.39·10⁻⁷'),     # B16 OUTSIDE 2.3993e-7
    ('REPORT.md', '≥ 5.1923106399 = K_TOP + 2.39·10⁻⁷'),            # B16 OUTSIDE 2.3993e-7
    # B17 = [21541/50000, 43087/100000]: cell positions and widths, not bounds
    ('WIDTHS.md', 'and four rounds near the fold (δ ∈ [0.0107, 0.0198])'),
    ('WIDTHS.md', 'cells at δ ∈ [0.0146, 0.0165] needed width 6.25·10⁻⁵'),
    ('WIDTHS.md', 'fold-block cells needed width 6.25·10⁻⁵, the first box'),
    ('REPORT.md', 'needed\nwidth 6.25·10⁻⁵ (B13–B16: 1.25·10⁻⁴)'),
    ('REPORT.md', 'needed width\n   6.25·10⁻⁵ instead of 1.25·10⁻⁴'),
    # B18 = [43087/100000, 43091/100000]: K_LO, cell widths, and B18 bounds that coincide with other boxes
    ('WIDTHS.md', '[51923051/10⁷, 1622597/312500] = [5.1923051, 5.1923104]'),
    ('WIDTHS.md', 'where K_LO = 5.1923051'),
    ('WIDTHS.md', 'lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.98·10⁻⁴'),   # B18 1.802e-6
    ('WIDTHS.md', 'h″ ∈ [−0.0208, −0.00437] on the Hopf cell'),                              # B18 -0.0043721
    ('WIDTHS.md', '(δ ∈ [0.0135, 0.0158]) needed width 6.25·10⁻⁵'),
    ('WIDTHS.md', 'cells of width 6.25·10⁻⁵ and with halvings on the DEC side'),
    ('REPORT.md', '[43087/100000, 43091/100000] (above B17, relative width 0.17 toward the Bautin width) and κ ∈ [5.1923051, 5.1923104]'),
    ('REPORT.md', '[51923051/10⁷, 1622597/312500] =\n[5.1923051, 5.1923104]'),
    ('REPORT.md', 'on the fold block (42 cells); h″ ∈ [−0.0208, −0.00437] on the Hopf cell'),   # B18 -0.0043721
    ('REPORT.md', 'run-end gain ≥ K_TOP + 5.77·10⁻⁸; fold value ≥ K_LO + 1.80·10⁻⁶'),       # B18 1.802e-6
    ('REPORT.md', 'fold needed width 6.25·10⁻⁵, and the DEC cells'),
    ('REPORT.md', 'needed fold-block cells of width 6.25·10⁻⁵'),
    ('README.md', '**Theorem W18**: [5.1923051, 5.1923104]'),
    # B19 = [43091/100000, 21547/50000]: earlier quotations that coincide with B19 values, cell
    # positions and widths, and B19 bounds that coincide with other boxes
    ('WIDTHS.md', 'sup h″ ≤ −0.0059 on the CONCAVE cells, and the fold lies'),   # B2 curvature
    ('WIDTHS.md', 'past the CONCAVE cells (δ ∈ [0.0018, 0.0043],'),
    ('WIDTHS.md', '0.0043]) and three just below the fold'),
    ('WIDTHS.md', 'past the CONCAVE cells (δ ∈ [0.0011, 0.0043]) and'),
    ('WIDTHS.md', '≥ 5.192306531531 + 0.0059·5·10⁻⁵ ≥ 5.1923068'),            # lower bound of the B17 slope, used as such
    ('WIDTHS.md', '5.192306902055 + 0.0049·4·10⁻⁵ ≥ 5.1923071 (B18 face and slope bounds)'),
    ('WIDTHS.md', 'lies 1.84·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 0.00305'),   # B19 1.848e-6
    ('WIDTHS.md', 'width 6.25·10⁻⁵ (40 cells of that width'),
    ('WIDTHS.md', '6.25·10⁻⁵. B20 = [21547/50000, 43097/100000] (ρ ≈ 0.18) certified at'),
    ('WIDTHS.md', '(4.0·10⁻⁷ at the run end'),                                     # B1 run end 4.02e-7
    ('REPORT.md', '= K_TOP + 4.0·10⁻⁷; fold value ≥ K_LO + 3.0·10⁻⁷'),            # B1
    ('REPORT.md', 'run-end gain ≥ K_TOP + 1.65·10⁻⁷; fold value ≥ K_LO + 1.84·10⁻⁶'),   # B19 1.848e-6
    ('REPORT.md', '6.25·10⁻⁵, and the DEC cells needed halvings out to δ ≈ 0.0093'),
    ('REPORT.md', 'width 6.25·10⁻⁵ instead of 1.25·10⁻⁴, and the B20 curvature margins'),
    # B20 = [21547/50000, 43097/100000]: earlier quotations that coincide with B20 values, cell
    # positions and widths, and B20 bounds that coincide with other boxes
    ('WIDTHS.md', 'toward the Bautin width: sup h″ ≤ −0.0017 on the CONCAVE cells (B2:'),
    ('WIDTHS.md', 'past the CONCAVE cells (δ ∈ [0.0002, 0.0048], down to width 5.95·10⁻⁵,'),
    ('WIDTHS.md', '≥ 5.192307148127 + 0.0042·3·10⁻⁵ ≥ 5.1923072'),             # derived lower bound at the face
    ('WIDTHS.md', 'lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.19·10⁻⁴'),   # B20 1.8016e-6
    ('WIDTHS.md', 'h″ ∈ [−0.0164, −0.00123] on the Hopf cell. The chart needed halvings past'),
    ('WIDTHS.md', 'the CONCAVE cells (δ ∈ [0.0009, 0.0088], down to width 2.27·10⁻⁴) and near'),
    ('WIDTHS.md', 'the fold (δ ∈ [0.0088, 0.0163]); every one of the 38 fold-block cells has'),
    ('WIDTHS.md', 'width 6.25·10⁻⁵, and the curvature minimum is attained in the first of'),
    ('WIDTHS.md', '| B20 | 1.67·10⁻⁴ | 0.18 |'),                                  # E_B - E_z
    ('REPORT.md', 'on the fold block (38 cells); h″ ∈ [−0.0164, −0.00123] on the Hopf cell;'),
    ('REPORT.md', 'run-end gain ≥ K_TOP + 7.10·10⁻⁸; fold value ≥ K_LO + 1.80·10⁻⁶;'),     # B20 1.8016e-6
    ('REPORT.md', 'Fold block [90/10⁴, 160/10⁴]; every fold-block cell has width 6.25·10⁻⁵.'),
    # B21 = [43097/100000, 43099/100000]
    ('WIDTHS.md', '≥ 5.192307301624 + 0.0034·3·10⁻⁵ ≥ 5.1923074 (B20'),          # derived lower bound at the face
    ('WIDTHS.md', 'cells, 26 have width 6.25·10⁻⁵ and 4 width 3.125·10⁻⁵'),
    ('WIDTHS.md', 'need fold cells finer than 6.25·10⁻⁵. The label check'),
    ('WIDTHS.md', 'Hopf cell continued to rise (B18 −0.00437,'),                     # B18 Hopf-cell bound
    ('REPORT.md', 'Fold block [80/10⁴, 150/10⁴]; 26 fold-block cells of width 6.25·10⁻⁵ and 4'),
    ('REPORT.md', 'width 6.25·10⁻⁵ or finer, and the upper curvature bound on the Hopf'),
    # B22 (WIDTHS §7zi, §7zj, §9): slab choice, positions of OPEN records, cell widths,
    # and B22 values that coincide with values of other boxes
    ('WIDTHS.md', 'κ_F(E_y, 43099/100000) ≥ 5.192307430097 + 0.0030·2·10⁻⁵ ≥ 5.1923074 (B21'),
    ('WIDTHS.md', 'without gap, so Lemma U (§6) applies. Stability as in W1 (det B̃ ≥ 0.2627;'),
    ('WIDTHS.md', 'lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.24·10⁻⁴,'),
    ('WIDTHS.md', 'halvings past the CONCAVE cells (δ ∈ [0.0009, 0.0073], down to width'),
    ('WIDTHS.md', '2.27·10⁻⁴) and near the fold (δ ∈ [0.0073, 0.0143], down to width'),
    ('WIDTHS.md', '1.25·10⁻⁴); all 15 fold-block cells have width 6.25·10⁻⁵. The label check'),
    ('WIDTHS.md', '6.25·10⁻⁵ (§7zi). With B22 the whole of W is certified (Corollary W-U18),'),
    ('REPORT.md', 'run-end gain ≥ K_TOP + 1.77·10⁻⁷; fold value ≥ K_LO + 1.80·10⁻⁶;'),
    ('REPORT.md', 'det B̃ ≥ 0.2627; tr DP ≥ 0.1000, det DP ≤ 0.7991; OUTSIDE gains'),
    ('REPORT.md', 'of width 6.25·10⁻⁵. No label was withdrawn by the check of `FAILED.md` W20.'),
    ('WIDTHS.md', '| 0.32–0.47 | 2.88·10⁻⁴ | 2.39·10⁻⁷ | 13.0 |'),  # B16 OUTSIDE 2.3993e-7   # B14 slab (exact)
]


def allowed(doc, txt, start, end):
    for d, phrase in ALLOW:
        if d != doc:
            continue
        i = txt.find(phrase, max(0, start - len(phrase)))
        while i != -1 and i <= start:
            if i + len(phrase) >= end:
                return True
            i = txt.find(phrase, i + 1)
    return False


def in_table_7t(txt, pos):
    a = txt.find('## 7t.')
    if a == -1 or pos < a:
        return False
    b = txt.find('\n## ', a + 1)
    if pos > b:
        return False
    line = txt[txt.rfind('\n', 0, pos) + 1:txt.find('\n', pos)]
    return re.match(r'\| B\d+ \|', line) is not None


def scan():
    bad = []
    items = []
    for name, q, side in margin_ends():
        mode_in, mode_out = (ROUND_CEILING, ROUND_FLOOR) if side == 'lo' else (ROUND_FLOOR, ROUND_CEILING)
        items += [(name, q, side, p) for p in signed_candidates(q, mode_in, mode_out)]
    for name, q, side in ends():
        mode_in, mode_out = (ROUND_CEILING, ROUND_FLOOR) if side == 'lo' else (ROUND_FLOOR, ROUND_CEILING)
        items += [(name, q, side, p) for p in signed_candidates(q, mode_in, mode_out)]
    for name, q, side, (s_in, s_out) in items:
        pat = re.compile(r'(?<![\d.])' + re.escape(s_in) + r'(?![\d⁰¹²³⁴⁵⁶⁷⁸⁹])')   # 10⁻¹ is not a prefix of 10⁻¹⁰
        for doc, txt in DOCS.items():
            for m in pat.finditer(txt):
                if txt[max(0, m.start() - 2):m.start()].strip() == '≈':
                    continue                    # floating-point survey values, no enclosure
                if allowed(doc, txt, m.start(), m.end()):
                    continue
                if doc == 'WIDTHS.md' and in_table_7t(txt, m.start()):
                    continue                    # checked exactly by table_7t()
                line = txt.count('\n', 0, m.start()) + 1
                bad.append((doc, line, m.start(), name, side, s_in, s_out, str(dec(q))[:22]))
    return bad


def parse_quote(t):
    """'−8.85·10⁻⁷', '0.00524' or '–' -> Fraction or None"""
    t = t.strip().replace('−', '-')
    if t == '–':
        return None
    if '·10' in t:
        m, e = t.split('·10')
        e = int(e.translate(str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹', '-0123456789')))
        return Fr(m) * Fr(10) ** e
    return Fr(t)


def table_7t():
    """every entry of the WIDTHS.md section-7t table is on the weak side of the
    exact assembly bound of its box (rounded toward zero)"""
    txt = DOCS['WIDTHS.md']
    sec = txt[txt.index('## 7t.'):]
    sec = sec[:sec.index('\n## ')]
    rows = [l for l in sec.splitlines() if re.match(r'\| B\d+ \|', l)]
    bad = []
    keys = ('assembly_dec_slope_max', 'assembly_inc_slope_min', 'assembly_convex_h2_min', 'assembly_concave_h2_max')
    seen = set()
    for l in rows:
        c = [x.strip() for x in l.strip('|').split('|')]
        tag = c[0]
        seen.add(tag)
        m = json.load(open(os.path.join(HERE, 'box_' + tag, 'margins.json')))
        for k, q in zip(keys, c[1:]):
            v = parse_quote(q)
            if (v is None) != (m[k] is None):
                bad.append((tag, k, q, m[k]))
            elif v is not None and not (v <= Fr(m[k]) if ASSEMBLY_SIDES[k] == 'lo' else v >= Fr(m[k])):
                bad.append((tag, k, q, m[k]))
    boxes = {os.path.basename(os.path.dirname(f))[4:] for f in glob.glob(os.path.join(HERE, 'box_B*', 'assembly.json'))}
    for t in sorted(boxes - seen):
        bad.append((t, 'missing from the section-7t table', None, None))
    return bad


def main(fix=False):
    for b in table_7t():
        print('TABLE_7T %s %s quoted %s, exact %s' % b)
    if table_7t():
        print('DECIMAL_AUDIT_FAIL (section-7t table)')
        return 1
    bad = scan()
    seen = set()
    for b in sorted(bad):
        key = (b[0], b[2], b[5])
        if key in seen:
            continue
        seen.add(key)
        print('INWARD %s:%d %s %s quoted %s (outward %s), exact %s' % (b[0], b[1], b[3], b[4], b[5], b[6], b[7]))
    if fix and bad:
        for doc in DOCS:
            txt = DOCS[doc]
            reps = {}
            for b in bad:
                if b[0] == doc:
                    reps[b[2]] = (b[5], b[6])
            for pos in sorted(reps, reverse=True):
                s_in, s_out = reps[pos]
                assert txt[pos:pos + len(s_in)] == s_in
                txt = txt[:pos] + s_out + txt[pos + len(s_in):]
            open(os.path.join(HERE, doc), 'w').write(txt)
        print('fixed %d quotations' % len(seen))
        return 0
    print('DECIMAL_AUDIT_%s (%d inward quotations)' % ('PASS' if not bad else 'FAIL', len(seen)))
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main(fix='--fix' in sys.argv))
