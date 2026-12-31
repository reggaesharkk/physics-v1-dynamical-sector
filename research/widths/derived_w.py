"""Derived bounds in the original gain e = kappa/tanh(1/E_z) from the exact
assembly of a width box (box_<tag>/assembly.json, hopf_surface.json), in Arb
at 200 bits with outward-rounded decimal output.  For E_z in [a, b]:
t(E_z) = tanh(1/E_z) is decreasing, t' = -sech^2(1/E_z)/E_z^2.
  e_F = kappa_F/t,  e_H = kappa_H/t,  e_H - e_F = (kappa_H - kappa_F)/t,
  d e_F/d E_z = kappa_F'/t + kappa_F sech^2(1/E_z)/(E_z^2 t^2)
(kappa_F' = d kappa_F/d E_z enclosed by the assembly; envelope theorem).
Usage: BOX_TAG=B1 python derived_w.py  -> box_<tag>/derived.json"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
from flint import arb, ctx
ctx.prec = 200
TAG = os.environ.get('BOX_TAG', 'B1')
D = os.path.join(HERE, 'box_' + TAG)
A = json.load(open(os.path.join(D, 'assembly.json')))
H = json.load(open(os.path.join(D, 'hopf_surface.json')))


def q(s):
    v = Fr(s)
    return arb(v.numerator) / arb(v.denominator)


def iv(lo, hi):
    return arb.union(q(lo), q(hi)) if not isinstance(lo, arb) else arb.union(lo, hi)


def lo_str(x, n=12):
    return (x.lower() - abs(x.lower()) * arb(10) ** (1 - n)).lower().str(n, radius=False)


def hi_str(x, n=12):
    return (x.upper() + abs(x.upper()) * arb(10) ** (1 - n)).upper().str(n, radius=False)


ez = iv(*A['box']['E_z'])
t = (1 / ez).tanh()
sech2 = 1 - t * t
kF = iv(*A['kappa_F'])
kH = iv(*H['kappa_H'])
sep = kH - kF
need_pos = (kH.lower() - kF.upper()) > 0
kFp = iv(*A['dkappaF_dEz'])
eF = kF / t
eH = kH / t
sep_e = sep / t
deF = kFp / t + kF * sech2 / (ez * ez * t * t)
deH = kH * sech2 / (ez * ez * t * t)
dsep = deH - deF
out = dict(box=A['box'], kappa_slab=A['kappa'],
           e_slab_at_Ez=dict(note='for each E_z the slab is e in [K_LO/t(E_z), K_TOP/t(E_z)]',
                             lower_end=[lo_str(q(A['kappa'][0]) / t), hi_str(q(A['kappa'][0]) / t)],
                             upper_end=[lo_str(q(A['kappa'][1]) / t), hi_str(q(A['kappa'][1]) / t)]),
           e_F=[lo_str(eF), hi_str(eF)], e_H=[lo_str(eH), hi_str(eH)],
           sep_kappa=[lo_str(kH.lower() - kF.upper() + arb(0)), hi_str(kH.upper() - kF.lower() + arb(0))],
           sep_e=[lo_str(arb(kH.lower() - kF.upper()) / t.upper()), hi_str(arb(kH.upper() - kF.lower()) / t.lower())],
           sep_positive=bool(need_pos),
           de_F_dEz=[lo_str(deF), hi_str(deF)], de_H_dEz=[lo_str(deH), hi_str(deH)],
           dsep_e_dEz=[lo_str(dsep), hi_str(dsep)], dkappa_F_dEz=A['dkappaF_dEz'])
json.dump(out, open(os.path.join(D, 'derived.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
assert need_pos
print('W_DERIVED_PASS')
