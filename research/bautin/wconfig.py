"""Box registry for the Bautin box: research/widths/wconfig.py, unchanged,
executed with one additional box tag and with its output directory under
research/bautin.

  BOXES['BA'] = '2/5,23/50,431041/1000000,4312/10000'
  OUT = research/bautin/box_<tag>

Everything else (the width-parameterised core modules, the absorbing box at
K_TOP, the installation of the slab and box on the reused drivers) is the
code of research/widths, executed verbatim.  The kappa slab comes from
wslab.py of this directory, imported first so that the module name wslab
resolves to it.  Import this module FIRST (run_widths.py does).
"""
import os, sys
_HERE_B = os.path.dirname(os.path.abspath(__file__))
if _HERE_B not in sys.path:
    sys.path.insert(0, _HERE_B)
import wslab                                   # noqa: E402,F401  (this directory)
assert os.path.dirname(os.path.abspath(wslab.__file__)) == _HERE_B
_PATH = os.path.abspath(os.path.join(_HERE_B, '..', 'widths', 'wconfig.py'))
_SRC = open(_PATH).read()
_A1 = "    'P0': '43/100,43/100,43/100,43/100',"
_A2 = "OUT = os.path.join(SRC, 'box_' + TAG)"
assert _SRC.count(_A1) == 1 and _SRC.count(_A2) == 1, 'research/widths/wconfig.py changed: update this registry'
_SRC = _SRC.replace(_A1, _A1 + "\n    'BA': '2/5,23/50,431041/1000000,4312/10000',   # the Bautin box (research/bautin)")
_SRC = _SRC.replace(_A2, "OUT = os.path.join(%r, 'box_' + TAG)" % _HERE_B)
__file__ = _PATH                               # SRC = research/widths inside the executed code
exec(compile(_SRC, _PATH, 'exec'))
__file__ = os.path.join(_HERE_B, 'wconfig.py')
