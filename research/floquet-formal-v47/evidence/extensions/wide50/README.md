# Four-step proof grouping

The accepted pilot covers steps 252 through 255. It uses the original exact
StepCertificate statements and the same checked core and center as the narrow
representation. The preceding 236 published real-step roots remain in place.
The pilot leaves 2,160 distinct real steps outstanding.

The wider generator groups at most four rows, with two-row groups at block
boundaries when needed. The new runner also verifies the earlier pilot using
its pinned original runner hash. The scheduler uses signed per-object receipts
and bounded parallel workers. The final theorem still requires all 48 shards.

Run the source-only audit from the research directory

    python evidence/extensions/sensitivity/audit_wide50.py --research . --evidence evidence/extensions/wide50

The kernel replay requires the pinned Lean and Mathlib versions, the original
centers and the authenticated V47 core. Run `run_wide51.py --help` for the
paths. Omit `--legacy-core` for a freshly built V47 core. Use the original
private signing key for a resumed run. The signed pilot log and source are
included. Private keys and Lean binaries are excluded.
