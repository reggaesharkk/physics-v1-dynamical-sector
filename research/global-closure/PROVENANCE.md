# Baseline and provenance

**Branch:** `research/global-dynamics-closure`
**Parent commit:** `d6d672fd32aa11d2f6c3dc97193adb06de36b8ad` (2026-12-14 18:51 +0530), head of `research/periodic-orbit-bounds`, which is the head of open pull request 5 ("Derive cycle mean and transverse contraction bounds for Appendix A v1.5").

## Choice of baseline

Branches inspected on 2026-12-14 (heads at that time):

| branch | head | status | relation |
|---|---|---|---|
| `main` | 57a624e | default | 31 commits behind the research head |
| `research/periodic-orbit-bounds` | d6d672f | PR 5, open | newest research: two-cycle certificate, fold, wider gain window, interior gain 5.292430, section count, attractor disk, strip exclusions |
| `docs/physics-v1.5-global-dynamics-readme` | 8197719 | PR 6, open | documentation only |
| `codex/v1-5-scope-and-floquet-correction` | aebabe3 | PR 3, draft | earlier scope correction |
| `docs/clarify-v15-evidence` | 3933a5d | PR 4, closed | merged into main history |

`research/periodic-orbit-bounds` contains every certificate this work builds on (cycle certificates at e = 5.292434, the section-count reduction, the attractor-disk theorem, the existing strip and sink-ball exclusions), and nothing later exists on another branch. It is therefore the latest appropriate research head. No existing file of the parent is modified by this branch except where stated in [AUDIT.md](AUDIT.md); all new material is in `research/global-closure/` and one new workflow.

## Execution environment

* Linux x86_64 container, 4 CPUs, 15 GB RAM.
* Python 3.13.18; python-flint 0.9.0 (Arb ball arithmetic), numpy 2.5.3, scipy 1.18.1, mpmath 1.4.1. CI uses Python 3.12 with the same python-flint pin ([interval-requirements.txt](../interval-requirements.txt)).
* Working precision 160 bits in all validated code (`ctx.prec = 160`).
* Lean 4.35.0 (official release archive), core library only, for [formal/](formal/).
* Floating-point code (`numtrace.py`, `trace_slope.py`, `trace_outer.py`, the numerical return times and eigenvectors) only chooses centres, slopes, frames and test vectors. No floating-point value is used as a bound.
