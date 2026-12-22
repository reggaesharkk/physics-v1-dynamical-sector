"""Test cgroup limits against synthetic trees."""
from pathlib import Path
import tempfile

from memory_limits55 import bounded_available_memory


with tempfile.TemporaryDirectory(prefix='floquet-memory-test-') as tmp:
    base = Path(tmp)
    if not base.name.startswith('floquet-memory-test-'): raise ValueError('temporary path')
    root = base / 'cgroup'; root.mkdir()
    membership = base / 'membership'
    def pair(folder, limit, usage, v1=False):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / ('memory.limit_in_bytes' if v1 else 'memory.max')).write_text(str(limit))
        (folder / ('memory.usage_in_bytes' if v1 else 'memory.current')).write_text(str(usage))
    pair(root, 1000, 100); pair(root / 'job', 700, 300); pair(root / 'job' / 'leaf', 'max', 10)
    membership.write_text('0::/job/leaf\n')
    assert bounded_available_memory(2000, root, membership, 'linux') == 400
    assert bounded_available_memory(200, root, membership, 'linux') == 200
    pair(root / 'memory' / 'group', 600, 250, True)
    membership.write_text('4:memory:/group\n')
    assert bounded_available_memory(2000, root, membership, 'linux') == 350
    assert bounded_available_memory(2000, root, membership, 'win32') == 2000
print('VERIFIED cgroup v1, v2, hierarchy and host bounds')
