#!/bin/bash
# Post-certificate steps for one width box, after run_box.sh: BOX_TAG=B8 ./post_box.sh
# exact assembly, derived bounds, margins, negative controls, Lean export and
# kernel check, seeded sampled replay of every ledger kind (not a complete replay).
set -u
cd "$(dirname "$0")"
: "${BOX_TAG:?set BOX_TAG}"
export BOX_TAG
L=box_$BOX_TAG/logs
run() { local log=$1; shift; "$@" > $log 2>&1; local rc=$?; echo "exit $rc" >> $log; echo "$(date -u +%H:%M) $BOX_TAG $(basename $log .log) exit $rc"; return $rc; }
run $L/assembly.log python3 wassemble.py || exit 1
grep -q W_ASSEMBLY_PASS $L/assembly.log || exit 1
run $L/derived.log python3 derived_w.py || exit 1
python3 margins_w.py > /dev/null || exit 1
run $L/negative_tests.log python3 negative_tests_w.py || exit 1
grep -q W_NEGATIVE_PASS $L/negative_tests.log || exit 1
NS=$( [ "$BOX_TAG" = B1 ] && echo W || echo W$BOX_TAG )
( cd formal && python3 gen_ledger_w.py > /dev/null ) || exit 1
grep -q "\`WLedger$BOX_TAG\b" formal/lakefile.lean || sed -i "s/\(roots := #\[.*\)\]/\1, \`WLedger$BOX_TAG]/" formal/lakefile.lean
( cd formal && lake build ) > $L/lean_build.log 2>&1 || exit 1
( cd formal && lake env lean Axioms$NS.lean ) > $L/lean_axioms.log 2>&1 || exit 1
! grep -E 'sorryAx|ofReduceBool|Classical' $L/lean_axioms.log || exit 1
S=$L/sampled_replay.log; : > $S
for k in floquet joins exterior cells chart; do echo "== $k" >> $S; python3 verify_w.py $k --sample 2 --seed 20261223 --procs 2 >> $S 2>&1 || exit 1; done
N=$(python3 -c 'import wslab; print(wslab.NCONE)')
for p in 0 $((N - 1)); do echo "== cone part $p" >> $S; PART=$p python3 verify_w.py cone --sample 2 --seed 20261223 --procs 2 >> $S 2>&1 || exit 1; done
echo "$(date -u +%H:%M) $BOX_TAG post done ($(grep -c W_REPLAY_ACCEPTED $S) sampled replays accepted)"
