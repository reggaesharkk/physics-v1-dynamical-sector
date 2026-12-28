"""Run a driver of research/widths on a box of this directory:
    BOX_TAG=BA python run_widths.py wcone.py [args...]
The registries wconfig.py and wslab.py of this directory are imported first,
then the driver file of research/widths is executed unchanged as __main__."""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig                                 # noqa: E402,F401  (this directory)
script = os.path.join(HERE, '..', 'widths', sys.argv[1])
sys.argv = [script] + sys.argv[2:]
runpy.run_path(script, run_name='__main__')
