"""Estimate available memory within Linux cgroup limits and host limits."""
from pathlib import Path
import sys


def bounded_available_memory(host_bytes, root=Path('/sys/fs/cgroup'),
                             membership=Path('/proc/self/cgroup'), platform=sys.platform):
    if not platform.startswith('linux'): return host_bytes
    root = Path(root)
    locations = {root, root / 'memory'}
    try: lines = Path(membership).read_text(encoding='ascii').splitlines()
    except OSError: lines = []
    for line in lines:
        parts = line.split(':', 2)
        if len(parts) != 3: continue
        _, controllers, location = parts
        if controllers and 'memory' not in controllers.split(','): continue
        rel = Path(location.lstrip('/'))
        if '..' in rel.parts: continue
        base = root / 'memory' if controllers else root
        here = base / rel
        while here != base:
            locations.add(here)
            here = here.parent
        locations.add(base)
    available = host_bytes
    for directory in locations:
        for limit_name, usage_name in (('memory.max', 'memory.current'),
                                       ('memory.limit_in_bytes', 'memory.usage_in_bytes')):
            try:
                limit = int((directory / limit_name).read_text(encoding='ascii').strip())
                usage = int((directory / usage_name).read_text(encoding='ascii').strip())
            except (OSError, ValueError):
                continue
            if 0 <= limit < 2**60 and usage >= 0:
                available = min(available, max(0, limit - usage))
    return available
