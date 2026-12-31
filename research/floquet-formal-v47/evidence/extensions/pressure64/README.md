# Memory-pressure retry

The signed failed attempt for WideChunk0720 was interrupted under memory
pressure after launching Lean. The same source and dependency binding was
subsequently accepted in wide58d. The failure has no accepted kernel verdict.

From the research directory run

    python evidence/extensions/sensitivity/audit_pressure64.py --research . --evidence evidence/extensions/pressure64
