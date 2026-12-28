"""Run a driver of research/widths on a box of this directory:
    BOX_TAG=BA python run_widths.py wcone.py [args...]
The registries wconfig.py and wslab.py of this directory are imported first,
then the driver file of research/widths is executed unchanged as __main__.
For a cone part (PART=k) the kappa sub-slab and the E_z sub-box of the part
are set before the registry is imported, exactly as research/widths/wcone.py
and verify_w.py do before their own import of wconfig (FAILED.md B17)."""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if os.environ.get('PART') is not None:
    import wslab                               # noqa: E402  (this directory)
    _i, _j = wslab.cone_index(int(os.environ['PART']))
    _lo, _hi = wslab.part(_i, wslab.CONE_PARTS)
    os.environ['KSLAB'] = '%s,%s' % (_lo, _hi)
    if wslab.CONE_EZ > 1:
        os.environ['CONE_EZPART'] = str(_j)
import wconfig                                 # noqa: E402,F401  (this directory)
script = os.path.join(HERE, '..', 'widths', sys.argv[1])
sys.argv = [script] + sys.argv[2:]
runpy.run_path(script, run_name='__main__')
