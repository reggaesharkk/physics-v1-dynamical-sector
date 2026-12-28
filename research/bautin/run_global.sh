#!/bin/bash
# Global exclusion pieces of research/widths (cone parts, exterior, physical
# ray cells) on the Bautin box: BOX_TAG=BA PROCS=3 ./run_global.sh
# Resumable as research/widths/run_box.sh: a stage whose log ends with
# "exit 0" is skipped, and every stage resumes from its results file.
set -u
cd "$(dirname "$0")"
: "${BOX_TAG:?set BOX_TAG}"
export BOX_TAG
P=${PROCS:-4}
NPARTS=$(python3 -c 'import sys; sys.path.insert(0, "."); import wslab; print(wslab.NCONE)')
mkdir -p box_$BOX_TAG/logs
stage() {
  local name=$1; shift
  grep -q "^exit 0" box_$BOX_TAG/logs/$name.log 2>/dev/null && return 0
  local s=$(date +%s)
  "$@" > box_$BOX_TAG/logs/$name.log 2>&1
  local rc=$?
  echo "exit $rc wall $(( $(date +%s) - s ))" >> box_$BOX_TAG/logs/$name.log
  echo "$(date -u +%H:%M) $BOX_TAG $name exit $rc"
  return $rc
}
for k in $(seq 0 $((NPARTS - 1))); do PART=$k PROCS=$P stage cone_part$k python3 run_widths.py wcone.py || exit 1; done
stage cone_check python3 -c 'import sys; sys.path.insert(0, "."); import wconfig as C; C.load_cone_parts(); print("W_CONE_PARTS_PASS")' || exit 1
PROCS=$P stage exterior python3 run_widths.py wexterior.py || exit 1
PROCS=$P stage cells python3 run_widths.py wcells.py || exit 1
echo "$(date -u +%H:%M) $BOX_TAG global pieces done"
