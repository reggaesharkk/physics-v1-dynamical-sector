"""Load the width-parameterised core modules before any reused driver.

Importing this module first guarantees that every later `import rigorous_return`,
`import rr4`, `import c2flow`, `import c2blow`, `import c2eps`, `import kbox`,
`import predictor` or `import graphnum` (also from modules of research/slab,
research/global-closure and research/hopf) returns the versions of this
directory, because they are then already in sys.modules.  The check at the end
refuses to continue otherwise.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import wpath  # noqa: F401
import widths
import rigorous_return, rr4, c2blow, c2flow, c2eps, kbox, predictor, graphnum
for _m in (rigorous_return, rr4, c2blow, c2flow, c2eps, kbox, predictor, graphnum):
    assert os.path.dirname(os.path.abspath(_m.__file__)) == HERE, _m.__file__
