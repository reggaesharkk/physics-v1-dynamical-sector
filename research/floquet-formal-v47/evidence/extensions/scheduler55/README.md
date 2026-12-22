# Cgroup-aware scheduling

This scheduler limits the worker count using both host and Linux cgroup memory
availability. The inner Lean process retains its 2,400 MiB limit and timeout.
The scheduler also monitors memory pressure and records a signed failure when
it stops a worker. Completed proof receipts remain reusable.

Synthetic tests cover cgroup v1, v2 and hierarchical limits. A verification
test rejected the incomplete campaign at the missing `Chunk0000`. The full
diagnostic remains private. The signed result binds its original hash.

From the research directory, run

    python evidence/extensions/sensitivity/audit_scheduler55.py --research . --evidence evidence/extensions/scheduler55
    python evidence/extensions/sensitivity/test_memory_limits55.py
