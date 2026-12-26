"""Module search order for the width-parameterised machinery.

research/widths comes first, so that rigorous_return, rr4, c2flow, c2blow,
c2eps, kbox, predictor and graphnum resolve to the width-parameterised
versions of this directory; research/slab, research/global-closure and
research/hopf follow (their drivers are reused unchanged and import the core
modules by name).  The pinned floating-point environment of slab/fpenv.py is
installed before numpy is loaded.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for d in ('slab', 'global-closure', 'hopf'):
    p = os.path.join(ROOT, d)
    if p not in sys.path:
        sys.path.append(p)
if sys.path[0] != HERE:
    if HERE in sys.path:
        sys.path.remove(HERE)
    sys.path.insert(0, HERE)
import fpenv
fpenv.ensure()
