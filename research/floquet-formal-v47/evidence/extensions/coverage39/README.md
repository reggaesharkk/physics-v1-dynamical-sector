# Accepted real-step root inventory

The inventory records 184 distinct accepted real-step indices, with the exact
root name, axiom list, signed receipt digest, root-bearing module time and peak
working set. The remaining 2,216 indices are listed explicitly. These counts
are separate from the 177 historical theorem-root checks through V43.

Run `python -B evidence/extensions/sensitivity/audit_coverage39.py --research . --commit <full-checkout-commit> --output <new-output-file>`
from the research directory. The script authenticates source-only receipts and
kernel logs without replaying integer arithmetic. Times and peaks are per
root-bearing module, so multiple roots in one module share the measurement.
This inventory does not establish the unconditional Floquet theorem.
