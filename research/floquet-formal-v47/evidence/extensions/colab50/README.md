# Floquet Colab recovery

Open `FloquetV50.ipynb` in Colab and mount the private Drive containing the
Floquet workspace. The notebook pins the base commit, tool commit, Lean archive
and Mathlib commit. It checks each source pin before execution. Results and
signing keys stay in the private Drive. No Git push is performed.

The default `all` phase resumes authenticated objects after runtime resets.
Keep the private signing key and the `runs-v50` directory. The notebook rejects
changed or unsigned receipts and stops if memory is insufficient. Set `PHASE`
to a specific listed stage to resume that stage. The complete run can take
many hours. The final theorem is accepted only after all shards are present.

The notebook syntax and Git pins were checked locally. A full live Colab run
has not been performed for this notebook.

    python evidence/extensions/sensitivity/audit_notebook50.py --research . --notebook evidence/extensions/colab50/FloquetV50.ipynb
