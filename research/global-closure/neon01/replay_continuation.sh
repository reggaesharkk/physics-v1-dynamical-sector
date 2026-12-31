#!/usr/bin/env bash
# Complete replay of the NEON-01 continuation prover.  Compiles the archived
# source, recomputes all segments, checks the ledger exactly and compares the
# canonical segment digest with the archive.  Writes to $OUT (default ./replay).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${OUT:-$HERE/replay}"
mkdir -p "$OUT"
cp "$HERE"/src_continuation/cont_prover.cpp "$HERE"/src/*.hpp "$OUT"/
cd "$OUT"
for h in iv.hpp ode_iv.hpp; do cmp "$HERE/src/$h" "$h"; done
FLAGS="-std=c++17 -O2 -frounding-math -fno-fast-math -ffp-contract=off -fopenmp"
g++ --version | head -1
g++ $FLAGS -o cont_prover cont_prover.cpp
python3 "$HERE/../tools/measure.py" replay_continuation.log -- ./cont_prover continuation_ledger.json
python3 "$HERE/check_continuation.py" continuation_ledger.json
python3 "$HERE/negative_continuation.py" continuation_ledger.json
