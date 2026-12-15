#!/usr/bin/env bash
# Complete replay of the NEON-01 global exclusion prover: the archived source
# and the source with check_every_step.patch applied.  Writes ledgers to
# $OUT (default ./replay) and compares them with the archived ledger.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${OUT:-$HERE/replay}"
mkdir -p "$OUT"
cp "$HERE"/src/*.hpp "$HERE"/src/kamke_excl_prover.cpp "$OUT"/
cd "$OUT"
cp kamke_excl_prover.cpp kamke_excl_prover_fixed.cpp
patch -s kamke_excl_prover_fixed.cpp < "$HERE/check_every_step.patch"
FLAGS="-std=c++17 -O2 -frounding-math -fno-fast-math -ffp-contract=off -fopenmp"
g++ --version | head -1
g++ $FLAGS -o prover_orig kamke_excl_prover.cpp
g++ $FLAGS -o prover_fixed kamke_excl_prover_fixed.cpp
for v in fixed orig; do
  python3 "$HERE/../tools/measure.py" "replay_$v.log" -- ./prover_$v "ledger_$v.json"
done
python3 "$HERE/audit_neon01.py" --ledger "$OUT/ledger_fixed.json" --compare "$OUT/ledger_orig.json"
