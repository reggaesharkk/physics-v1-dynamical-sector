#!/bin/bash
# Build the CAPD library (CAPD::DynSys, pinned commit, GPL) and the validated
# s-chart integrator schart.cpp of this directory.
#   ./build.sh            -> ../build/schart   (CAPD_BUILD=<dir> to change)
# Compiler flags: -O2 -frounding-math (CAPD) and -ffp-contract=off (no fused
# multiply-add contraction), no -march: the interval results are reproducible
# bit for bit across x86-64 processors.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${CAPD_BUILD:-$HERE/../build}
CAPD_COMMIT=99f53fd7a6fb9087c9f83f7e1ce15c2fbcc138bb
mkdir -p "$OUT"
if [ ! -f "$OUT/capd-lib/libcapd.a" ]; then
  rm -rf "$OUT/capd-src" && mkdir -p "$OUT/capd-src"
  git -C "$OUT/capd-src" init -q
  git -C "$OUT/capd-src" fetch -q --depth 1 https://github.com/CAPDGroup/CAPD.git $CAPD_COMMIT
  git -C "$OUT/capd-src" checkout -q FETCH_HEAD
  mkdir -p "$OUT/capd-lib"
  (cd "$OUT/capd-lib" && cmake "$OUT/capd-src" -DCMAKE_BUILD_TYPE=Release -DCAPD_ENABLE_MULTIPRECISION=OFF > cmake.log \
     && make -j"${JOBS:-4}" capd > make.log)
fi
FLAGS=$("$OUT/capd-lib/bin/capd-config" --cflags --libs)
g++ -O2 -ffp-contract=off "$HERE/schart.cpp" $FLAGS -o "$OUT/schart"
echo "built $OUT/schart (CAPD $CAPD_COMMIT, $(g++ --version | head -1))"
