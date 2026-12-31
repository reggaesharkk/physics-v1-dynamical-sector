# Floquet Colab V58

This notebook pins the exact research and tool commits, Lean release archive,
and Mathlib revision. It runs the e=20 Floquet proof campaign through the
unconditional `FloquetConcreteLedger.verified_floquet_return` root. The
epsilon=0.43 bistability campaign remains separate.

The private Drive keeps the signing key and resumable object store. The
notebook reuses the V55 store and verifies signed receipts before reuse. It
uses bounded workers and four-block certificate groups. A full run can take
many hours. The notebook never publishes artifacts or keys.

The notebook syntax, pins and reset logic were audited locally. A live Colab
run has not been performed in this environment. Local kernel results are
recorded separately in the signed research evidence.

From the research directory, run

    python evidence/extensions/sensitivity/audit_notebook58.py --research . --notebook evidence/extensions/colab58/FloquetV58.ipynb --manifest evidence/extensions/colab58/manifest.json
