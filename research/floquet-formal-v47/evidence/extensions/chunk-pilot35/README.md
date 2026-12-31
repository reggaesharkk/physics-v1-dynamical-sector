# Signed production pilot

The two real-step certificates at indices 172 and 173 were checked together by
Lean 4.35.0. The source, kernel output, signed receipt, support source and logs,
and the bound support-object hash chain are included. Compiled objects and
private signing keys are excluded. The result has 18 checked roots and uses only
`propext`, `Classical.choice` and `Quot.sound`.

From the research directory run `python -B evidence/extensions/sensitivity/verify_chunk_pilot35.py --research . --commit <full-checkout-commit>`.
The notebook pins commit 128967f73392400e70680c3e584bbb243c2bf182. Its output
and signing key remain in the user's private Drive. A fresh runtime rebuilds
the Lean environment and checks saved receipts before reuse.
