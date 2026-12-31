"""Negative controls for wunion.py: each corruption of the per-box records
must be rejected (UnionError).  The records are loaded once and corrupted in
memory; no file is changed.
Usage: python negative_tests_union.py B2 B3   (prints UNION_NEGATIVE_TESTS_PASS)
"""
import copy, sys
from fractions import Fraction as Fr
import wunion as U

TAGS = sys.argv[1:] or ['B2', 'B3']
BASE = {t: U.load(t) for t in TAGS}
U.compose(TAGS)                                     # the uncorrupted union passes


def run(name, mutate, tags=TAGS):
    recs = copy.deepcopy(BASE)
    mutate(recs)
    orig = U.load
    U.load = lambda t: recs[t]
    try:
        U.compose(tags)
    except U.UnionError as ex:
        print('REJECTED  %-62s %s' % (name, str(ex)[:70]))
        return True
    finally:
        U.load = orig
    print('ACCEPTED  %s' % name)
    return False


a, b = TAGS[0], TAGS[1]
cases = [
    ('gap between the E_z ranges', lambda r: r[b]['ez'].__setitem__(0, r[b]['ez'][0] + Fr(1, 10**7))),
    ('overlap of the E_z ranges', lambda r: r[b]['ez'].__setitem__(0, r[b]['ez'][0] - Fr(1, 10**7))),
    ('different E_y ranges', lambda r: r[b]['ey'].__setitem__(1, Fr(47, 100))),
    ('fold surface below the slab of one box', lambda r: r[b]['kF'].__setitem__(0, r[b]['k'][0] - Fr(1, 10**9))),
    ('fold above the Hopf surface on one box', lambda r: r[a]['kF'].__setitem__(1, r[a]['kH'][0] + Fr(1, 10**12))),
    ('Hopf surface above the slab top', lambda r: r[a]['kH'].__setitem__(1, r[a]['k'][1] + Fr(1, 10**9))),
    ('fold surface not increasing on one box', lambda r: r[b]['dk'].__setitem__(0, Fr(-1, 10**3))),
    ('derived bounds without positive separation', lambda r: r[a]['D']['sep_e'].__setitem__(0, '-1e-6')),
    ('fold enclosures disjoint on the common face',
     lambda r: r[b]['kF'].__setitem__(0, r[a]['kF'][1] + Fr(1, 10**12))),
    ('slab tops differ with the Hopf surface above the lower top',
     lambda r: r[b]['k'].__setitem__(1, r[a]['kH'][1] - Fr(1, 10**12))),
]
for p, q in zip(TAGS[1:], TAGS[2:]):               # further faces of a union of three or more boxes
    face = ' (face %s/%s)' % (p, q)
    cases += [
        ('gap between the E_z ranges' + face,
         lambda r, q=q: r[q]['ez'].__setitem__(0, r[q]['ez'][0] + Fr(1, 10**7))),
        ('overlap of the E_z ranges' + face,
         lambda r, q=q: r[q]['ez'].__setitem__(0, r[q]['ez'][0] - Fr(1, 10**7))),
        ('different E_y ranges' + face, lambda r, q=q: r[q]['ey'].__setitem__(1, Fr(47, 100))),
        ('fold enclosures disjoint on the common face' + face,
         lambda r, p=p, q=q: r[q]['kF'].__setitem__(0, r[p]['kF'][1] + Fr(1, 10**12))),
        ('fold surface below the slab of one box' + face,
         lambda r, q=q: r[q]['kF'].__setitem__(0, r[q]['k'][0] - Fr(1, 10**9))),
        ('fold above the Hopf surface on one box' + face,
         lambda r, q=q: r[q]['kF'].__setitem__(1, r[q]['kH'][0] + Fr(1, 10**12))),
    ]
ok = all([run(n, m) for n, m in cases])
ok = run('a single box', lambda r: None, tags=TAGS[:1]) and ok
extra = 1
if len(TAGS) > 2:                                   # dropping an interior box leaves a gap
    ok = run('an interior box left out', lambda r: None, tags=TAGS[:1] + TAGS[2:]) and ok
    extra += 1
if not ok:
    raise SystemExit('a corrupted union was accepted')
print('%d corruptions rejected' % (len(cases) + extra))
print('UNION_NEGATIVE_TESTS_PASS')
