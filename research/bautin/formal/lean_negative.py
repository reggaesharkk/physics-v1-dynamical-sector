"""Hostile controls for the Lean bookkeeping of the Bautin box: each corruption
alters one entry of the generated BLedger.lean (in a temporary copy of this
directory) and `lake build` must fail, i.e. the kernel must reject the
corrupted ledger.  Needs `lake` on PATH (Lean v4.35.0).
Usage: python lean_negative.py   (prints BA_LEAN_NEGATIVE_PASS)"""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ('SlabCoverage.lean', 'BLedger.lean', 'HopfIdeal.lean', 'lakefile.lean', 'lean-toolchain')


def sub_once(pat, fn, txt):
    m = re.search(pat, txt)
    if m is None:
        raise SystemExit('corruption pattern not found: ' + pat)
    return txt[:m.start()] + fn(m) + txt[m.end():]


def ray_gap(t):
    """first cell of the second ray chunk ends one unit earlier: a gap"""
    return sub_once(r'def ray1 : List Cell := \[⟨(\d+), (\d+), (\d+)⟩',
                    lambda m: 'def ray1 : List Cell := [⟨%s, %d, %s⟩' % (m.group(1), int(m.group(2)) - 1, m.group(3)), t)


def ray_tag(t):
    """a ray cell tagged 1 (neither excluded nor gain-checked)"""
    return sub_once(r'def ray0 : List Cell := \[⟨(\d+), (\d+), 0⟩',
                    lambda m: 'def ray0 : List Cell := [⟨%s, %s, 1⟩' % (m.group(1), m.group(2)), t)


def dchart_first(t):
    """the delta-chart starts with an EXCLUDED cell"""
    return sub_once(r'def dchart0 : List Cell := \[⟨0, (\d+), 1⟩',
                    lambda m: 'def dchart0 : List Cell := [⟨0, %s, 0⟩' % m.group(1), t)


def dchart_after_link(t):
    """a UNIQUE cell after the link cell (last delta cell relabelled 1)"""
    last = None
    for m in re.finditer(r'def dchart\d+ : List Cell := \[(.*)\]\n', t):
        last = m
    if last is None:
        raise SystemExit('delta-chart chunk not found')
    body = last.group(1)
    body2 = re.sub(r', (\d)⟩$', ', 1⟩', body)
    if body2 == body:
        raise SystemExit('last delta cell not found')
    return t[:last.start(1)] + body2 + t[last.end(1):]


def scol_word(t):
    """a CONVEX tag after the INC block of the first column"""
    m = re.search(r'def col0_0 : List Cell := \[(.*)\]\n', t)
    if m is None:
        raise SystemExit('column chunk not found')
    body = m.group(1)
    body2 = re.sub(r', 3⟩$', ', 2⟩', body)
    if body2 == body:
        raise SystemExit('last s-cell of the first column is not INC')
    return t[:m.start(1)] + body2 + t[m.end(1):]


def meets_ray(t):
    """the chart top and the end of the ray ledger no longer meet"""
    return sub_once(r'theorem dchart_meets_ray : (\d+) \* denC',
                    lambda m: 'theorem dchart_meets_ray : %d * denC' % (int(m.group(1)) - 1), t)


def bracket(t):
    """the closed-form Bautin bracket moved outside the direct one"""
    return sub_once(r'theorem brackets : (\d+) < (\d+) ∧ (\d+) ≤ (\d+)',
                    lambda m: 'theorem brackets : %s < %s ∧ %d ≤ %s' % (m.group(1), m.group(2),
                                                                         int(m.group(4)) + 1, m.group(4)), t)


def link_reach(t):
    """the link beyond the s-chart reach"""
    return sub_once(r'def linkLo : Nat := (\d+)', lambda m: 'def linkLo : Nat := %d' % (10 * int(m.group(1))), t)


def hopf_entry(t):
    """HopfIdeal.lean: the entry 104*kappa*a21 = 540 changed to 541"""
    return sub_once(r'\| 2, 0 => 540 ', lambda m: '| 2, 0 => 541 ', t)


def hopf_crossing(t):
    """HopfIdeal.lean: the crossing rate claimed to be 170/2229"""
    return sub_once(r'= 169 \* \(16 \*', lambda m: '= 170 * (16 *', t)


# corruptions of HopfIdeal.lean (the others alter BLedger.lean)
HOPF = [('idealized Hopf matrix entry changed', hopf_entry), ('crossing rate changed', hopf_crossing)]

CORRUPTIONS = [('gap in the ray ledger', ray_gap), ('ray cell with tag 1', ray_tag),
               ('delta-chart starting with an EXCLUDED cell', dchart_first),
               ('UNIQUE delta cell after the link', dchart_after_link),
               ('CONVEX s-cell after the INC block', scol_word),
               ('chart top and ray ledger do not meet', meets_ray),
               ('Bautin brackets not nested', bracket), ('link beyond the s-chart reach', link_reach)]


def build(d):
    p = subprocess.run(['lake', 'build'], cwd=d, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr)


def main():
    src = open(os.path.join(HERE, 'BLedger.lean')).read()
    bad = 0
    with tempfile.TemporaryDirectory() as d:
        for f in FILES:
            shutil.copy(os.path.join(HERE, f), d)
        rc, log = build(d)
        if rc != 0:
            raise SystemExit('the uncorrupted ledger does not build:\n' + log[-2000:])
        hsrc = open(os.path.join(HERE, 'HopfIdeal.lean')).read()
        for fname, base, todo in (('BLedger.lean', src, CORRUPTIONS), ('HopfIdeal.lean', hsrc, HOPF)):
            for name, fn in todo:
                t = fn(base)
                assert t != base
                open(os.path.join(d, fname), 'w').write(t)
                rc, log = build(d)
                err = [l for l in log.splitlines() if 'error' in l][:1]
                print('rejected' if rc != 0 else 'ACCEPTED', '|', name, '|', (err[0][:90] if err else ''), flush=True)
                bad += rc == 0
            open(os.path.join(d, fname), 'w').write(base)
    print(len(CORRUPTIONS) + len(HOPF), 'Lean corruptions')
    if bad:
        raise SystemExit('%d Lean corruptions accepted' % bad)
    print('BA_LEAN_NEGATIVE_PASS')


if __name__ == '__main__':
    main()
