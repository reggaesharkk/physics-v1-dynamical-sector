# Neutral multiplier and the sharded Floquet theorem

The five new Lean roots extend the existing section and sharded results. The
strict transverse row bounds exclude a generalized eigenvector at multiplier
one. For the transported nonzero tangent `v`, the equation `Mw = w + z v`
implies `z = 0` and `w = q v` over the complex numbers. This also identifies the
one-eigenspace. The existing eigenvalue alternative remains in the conclusion.

`sharded_floquet_simple` constructs the periodic trajectory and the same
monodromy from the 48 blocks of 50 steps. Its premises include the individual
step certificates, frame checks, joins, center and tube relations, initial and
terminal identities, and duration bounds. Those premises still need to be
instantiated for the full numerical ledger. The theorem does not assert that
the unfinished ledger has passed. The model uses the existing e=20 wall field.
The epsilon=0.43, e=5.292434 bistability model is outside this certificate.

The adjacent JSON and log files record the three actual Lean invocations.
All five printed roots reported only `propext`, `Classical.choice` and
`Quot.sound`. The recorded runs used previously checked local dependency
objects. The source closure can be rebuilt independently from the pinned
Git tree and dependencies using the commands below.

Run with a checkout at the exact published commit, Git line-ending conversion
disabled, Lean 4.35.0 and the clean pinned Mathlib checkout with its build cache.
Set `R` to the `research/floquet-formal-v47` directory and `C` to the full
40-character commit containing these files. Set `M` to the Mathlib checkout
at commit `56a005855ea17e0b0958f73ec801ae140b0a1679`.

```text
python R/evidence/extensions/sensitivity/verify_simplicity19.py --research R --commit C
python R/evidence/extensions/sensitivity/verify_simplicity19.py --research R --commit C --rebuild --mathlib M --build-dir NEW_EMPTY_DIRECTORY
```

The first command checks recorded source and log bindings and resolves the
tracked source closure. The second also checks the toolchain and Mathlib pin,
then builds that closure in dependency order. The source check requires exact
Git blob bytes. The rebuild may take substantial time and memory. A stored log
alone is not proof of a fresh kernel run.

The first local setup attempts failed on missing Mathlib/Batteries search
paths. A subsequent Lean run found two multiplication-order mismatches in the
normalized tangent arguments. The corrected source is the one bound to the
successful logs. Earlier campaign evidence and failed attempts remain intact.
