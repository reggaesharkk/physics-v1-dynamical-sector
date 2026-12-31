# Floquet Colab V55

This notebook pins the research checkout, tool commit, Lean archive and
Mathlib commit. It uses cgroup-aware memory bounds and keeps all run objects
and the signing key in the private Drive workspace. It never pushes to GitHub.

V55 reuses the V50 private object store. Existing objects are authenticated
before use. The default phase runs wide shards, the narrow compatibility
shards, the ledger and the final kernel check. Interrupted runs can resume
with the same private key and receipts. A full run can take many hours.

The notebook syntax and all Git pins were checked locally. A live Colab run
was unavailable in this environment.

From the research directory, run

    python evidence/extensions/sensitivity/audit_notebook55.py --research . --notebook evidence/extensions/colab55/FloquetV55.ipynb --manifest evidence/extensions/colab55/manifest.json
