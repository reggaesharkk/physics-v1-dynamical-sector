# V47f Colab resume

`FloquetV47f.ipynb` pins commit `ec996913d8a85b8df47072adb69ab8a86fa3fdd8`.
It checks the private checkpoint hash and the pinned Lean and Mathlib revisions.
Existing signed integer receipts are verified before missing roots are built.
The tube, inflated and affine runners likewise resume their signed shards.
The real-step runner retains each `.olean` with its signed receipt and log.

The notebook embeds `colab_olean8.py` and checks its SHA-256. A fresh analytic
build is checked against its source plan, then its dependency manifest is signed
with the private key. On a reset the cached manifest signature, source plan,
build report and every object hash are checked before reuse. The cache is tied
to the pinned commit and platform. Invalid caches or receipts are rejected.

Use `MODE = "verify"` to verify existing records without a signing key. A run
requires the `FLOQUET_V47_SIGNING_KEY` Colab Secret matching `policy.json`.
The key is written to private runtime storage temporarily and removed on exit.
Use one runtime per output directory. `STOP` can limit a run to a prefix and
`REAL_WORKERS` controls concurrent Lean processes. Keep the private checkpoint,
key, outputs and cache in private Drive storage. No notebook cell uploads them.

The complete real-step object set is estimated at roughly 22 GB based on the
measured Windows objects. Linux object sizes can differ. Allow additional space
for integer evidence and the analytic cache. The notebook was syntax checked
locally. Its cache authentication tests use disposable generated keys and data.
