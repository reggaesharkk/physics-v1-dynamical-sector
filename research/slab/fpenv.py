"""Pinned floating-point environment for the slab computations.

The validated enclosures are rigorous whatever floating-point seeds they start
from, but the seeds (the Lohner frames from numpy.linalg.qr, the shooting
centres from scipy's DOP853 and numpy.linalg.solve) pass through OpenBLAS and
numpy SIMD kernels that are chosen at run time from the CPU.  Different
kernels change the summation order and therefore the seeds, the boxes and, for
a few marginal cells, the outcome.  To make every ledger entry reproducible
bit for bit on any x86-64 machine with AVX2 and FMA, the kernels are pinned:

  OPENBLAS_CORETYPE=Haswell            (AVX2/FMA kernels, present on all such CPUs)
  OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1
  NPY_DISABLE_CPU_FEATURES=X86_V4 ...  (numpy's AVX-512 dispatch paths off)

ensure() must run before numpy is imported.  It sets the variables and refuses
to continue if numpy was already loaded in an unpinned environment.
"""
import os
import sys

PINNED = {
    'OPENBLAS_CORETYPE': 'Haswell',
    'OPENBLAS_NUM_THREADS': '1',
    'OMP_NUM_THREADS': '1',
    'NPY_DISABLE_CPU_FEATURES': 'X86_V4 AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR',
}


def pinned():
    return all(os.environ.get(k) == v for k, v in PINNED.items())


def ensure():
    if pinned():
        return
    if 'numpy' in sys.modules or 'scipy' in sys.modules:
        raise RuntimeError('numpy was imported before the floating-point environment was pinned; '
                           'import fpenv and call fpenv.ensure() first')
    os.environ.update(PINNED)


def describe():
    return {k: os.environ.get(k) for k in PINNED}
