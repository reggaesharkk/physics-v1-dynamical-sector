#!/usr/bin/env bash
set -euo pipefail
P="$(cd -- "$(dirname -- "$0")" && pwd)"
python3 -B "$P/verify_package.py"
exec /usr/bin/time -v python3 -B "$P/audit_v3.py" \
  --report "$HOME/floquet-primitives-v3-result-7bb6f13.json"
