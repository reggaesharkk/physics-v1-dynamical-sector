# Additional signed real-step shards

The included Lean sources, signed receipts and kernel logs cover indices
162 through 165 and 174 through 175. Index 165 also appears in the earlier
five-row pilot. The shared support-object hash chain is bound by the signed
pilot in `chunk-pilot35`. No compiled objects or private keys are included.

Run `python -B evidence/extensions/sensitivity/verify_chunk_evidence37.py --research . --commit <full-checkout-commit>`
from the research directory. The verifier regenerates the exact source from
the authenticated integer rows and checks each kernel verdict.
