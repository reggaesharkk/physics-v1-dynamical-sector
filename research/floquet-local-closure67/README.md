# Completed closure

The final theorem has a recorded Lean acceptance and strict independent
Nanoda acceptance. See [the consolidated research README](../floquet-consolidated/README.md)
and [the final assurance report](../floquet-consolidated/assurance/FINAL_ACCEPTANCE.md).
The recovery instructions below are historical.

---

# Local Floquet closure recovery

This source bundle resumes the Floquet return-map proof using the original signed step receipts. It preserves earlier attempts and never treats the 2,400 step receipts as acceptance of the final theorem.

## Pinned inputs

- Baseline repository commit `13a039e54e4f9212be51fb728e23bde32a0bc20f`
- Lean 4.35.0, Git `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`
- Mathlib Git `56a005855ea17e0b0958f73ec801ae140b0a1679`
- Python 3 with `cryptography`, Git, Elan and Lake on PATH
- The existing private campaign directory and its signed receipts, compiled objects, historical Git commits, and authorized local signing key

The private archive, signing key and private evidence are excluded. Existing receipts require their original verification policy and the local signing key used to create new receipts. Do not generate a replacement key for existing signed objects.

## Resume

The campaign work directory must contain `repro-checkout-8bd` at the pinned baseline, `mathlib` at its pin, `sealed-run41`, `wide-run50`, `center-union33`, `port-prod36`, the prior return and ledger test directories, and `private/signing.key`. The original campaign layout is required by the runners.

From this bundle, run `python -B install_bundle67.py <campaign-directory>` to validate source hashes and copy missing sources. The installer refuses to overwrite differing files. In the campaign directory, run `python -B -u resume67.py`. It validates signed receipts, builds only missing modules, and retains failed attempts. The final expected root is `FloquetConcreteLedger.verified_floquet_return` in `final57/VerifiedReturn57`.

The scheduler uses an exclusive lock. It retries authenticated memory-pressure failures and stops on other failures for investigation. Run again after a stopped process to resume from the signed objects. Check `receipt.json` and `lean.log` for exact verdicts and resource measurements. The signed receipt binds the source, toolchain, dependencies, scope and theorem roots.

`MANIFEST.sha256` covers the byte-exact source files. The local Git attributes disable text conversion for these files. No remote push, merge, release or DOI change is part of this procedure.

## Final composition recovery

Once all 12 groups are present, `python -B -u watch68.py` resumes only the final composition. It waits for memory and disk, retains failed attempts, and retries authenticated transient file-read or memory-pressure failures up to five times. It stops on other failures. Monitor `closure68-watch.log` and `closure68-run.log`. Do not run it alongside `resume67.py`; both share the same exclusive lock.

`watch69.py` uses `run_verified_return69.py` to try the unchanged final theorem with a 2048 MiB limit. An authenticated memory-limit failure switches subsequent attempts to 2400 MiB once resources permit. Existing group receipts remain bound to their original runners. Monitor `closure69-watch.log` and `closure69-run.log`. This does not imply final kernel acceptance.

`guardian70.py` supports a one-time Windows Task Scheduler safeguard. It waits for the existing watcher, resumes only if interrupted, and removes its own task when done. It requires the original process ID and creation time, task name and Git executable directory.

The `71` runner ports the final theorem to a Lean module boundary to avoid loading transitive private IR. `watch71.py` and `guardian71.py` preserve the existing proof and wait for the previous worker before starting the revised final composition. Final acceptance remains to be checked.

The `72`–`74` recovery ports the four accepted analytical sources to Lean modules. `run_return_ports74.py` authenticates the prior sources and receipts, preserving earlier port verdicts. `launch74.py` runs the ports and `watch74.py` through a one-time Windows task. The final theorem still requires its own accepted kernel receipt.

## Accepted final verdict

`verdict75/verdict.json` records the authenticated final kernel result and the exact statement. The accompanying Lean sources and final axiom log are byte-hashed in `verdict75/SHA256SUMS`. The original signed receipts and compiled artifacts remain local. Run `launch75.py` through the one-time task setup described above, or run `run_return_ports74.py` followed by `watch75.py` in the prepared campaign directory. Existing accepted objects are verified and reused.
