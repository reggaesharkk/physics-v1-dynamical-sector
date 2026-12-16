#!/bin/sh
# SHA-256 manifest of the slab evidence (run from research/slab).
set -e
ls *.py *.json *.jsonl *.md *.hpp *.cpp logs/* formal/*.lean formal/*.py formal/lean-toolchain 2>/dev/null \
  | grep -v '^SHA256SUMS$' | LC_ALL=C sort | xargs sha256sum > SHA256SUMS
echo "$(wc -l < SHA256SUMS) files"
