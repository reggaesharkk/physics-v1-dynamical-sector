# Concrete assembly with five real steps

`ConcretePartial32.lean` removes indices 165 through 169 from the remaining
`StepCertificate` assumptions using the accepted `RealBind0165` proofs. The
result retains the full `sectionPeriodicSimpleConclusion` statement. The other
2,395 real steps remain explicit hypotheses.

`run_partial32.py` verifies the signed ledger and the signed generated pilot
before checking this assembly with Lean. Use a clean full-history checkout at
`C`, pinned Mathlib at `M`, the ledger output `L`, the pilot output `P`, and its
center output `B`. Repeat `--center-build` for disjoint center directories.

```text
python -B R/evidence/extensions/sensitivity/run_partial32.py --research R --commit C --mathlib M --center-build B --ledger-build L --real-build P --out O --key-file PRIVATE_KEY
python -B R/evidence/extensions/sensitivity/run_partial32.py --research R --commit C --mathlib M --center-build B --ledger-build L --real-build P --out O --verify-only
```

Add `--local-signer` for independently signed runs. Its key must remain outside
the checkout and output. The source-only published pilot can be checked with
`verify_generated_pilot31.py`; rebuilding its objects requires the generated
step runner. The policy key is required only to reproduce policy-signed receipts.
