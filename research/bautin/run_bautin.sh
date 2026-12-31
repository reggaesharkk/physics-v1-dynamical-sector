#!/bin/bash
# Bautin-box certificates after the global pieces (run_global.sh):
#   PROCS=4 ./run_bautin.sh
# delta-chart (bchart.py), s-chart cells, s-joins and E-joins (schart_run.py),
# point jets at s = 0 (bpoint.py), trace and determinant bounds on the UNIQUE
# delta-cells (bfloquet.py), exact assembly (bassemble.py).  Resumable: a stage
# whose log ends with "exit 0" is skipped, and the chart and joins stages
# resume from their results files.  The s-chart needs ../build/schart
# (./capd/build.sh).
set -u
cd "$(dirname "$0")"
export BOX_TAG=BA
P=${PROCS:-4}
mkdir -p box_BA/logs
stage() {
  local name=$1; shift
  grep -q "^exit 0" box_BA/logs/$name.log 2>/dev/null && return 0
  local s=$(date +%s)
  "$@" > box_BA/logs/$name.log 2>&1
  local rc=$?
  echo "exit $rc wall $(( $(date +%s) - s ))" >> box_BA/logs/$name.log
  echo "$(date -u +%H:%M) BA $name exit $rc"
  return $rc
}
grep -q "^exit 0" box_BA/logs/cone_check.log 2>/dev/null || { echo "run run_global.sh first"; exit 1; }
PROCS=$P stage bchart python3 bchart.py || exit 1
PROCS=$P stage schart_cells python3 schart_run.py cells || exit 1
PROCS=$P stage schart_joins python3 schart_run.py joins || exit 1
PROCS=$P stage schart_ejoins python3 schart_run.py ejoins || exit 1
stage bpoint python3 bpoint.py || exit 1
PROCS=$P stage floquet python3 bfloquet.py || exit 1
stage assembly python3 bassemble.py || exit 1
echo "$(date -u +%H:%M) BA certificates done"
