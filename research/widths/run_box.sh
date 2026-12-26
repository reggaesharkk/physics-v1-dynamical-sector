#!/bin/bash
# Certificate pipeline for one width box: BOX_TAG=B3 ./run_box.sh
# Resumable: every stage resumes from its results file, and a stage whose
# log ends with "exit 0" is skipped.  The exact assembly, derived bounds,
# negative controls and Lean export are run afterwards (README.md).
set -u
cd "$(dirname "$0")"
: "${BOX_TAG:?set BOX_TAG}"
export BOX_TAG
NPARTS=$(python3 -c 'import wslab; print(wslab.NCONE)')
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
stage hopf_surface python3 hopf_surface.py || exit 1
for k in $(seq 0 $((NPARTS - 1))); do PART=$k PROCS=4 stage cone_part$k python3 wcone.py || exit 1; done
stage cone_check python3 -c 'import wconfig as C; C.load_cone_parts(); print("W_CONE_PARTS_PASS")' || exit 1
PROCS=4 stage exterior python3 wexterior.py || exit 1
PROCS=4 stage cells python3 wcells.py || exit 1
PROCS=4 stage chart python3 wchart.py run || exit 1
PROCS=4 stage floquet python3 wfloquet.py || exit 1
PROCS=4 stage joins python3 wjoins.py || exit 1
echo "$(date -u +%H:%M) $BOX_TAG pipeline done"
