"""Canonical V47 source generation from the pinned private V45 checkpoint."""
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import types
import zipfile
from shared import core_from_pilot, share, statement, wall
from lean_chunk import transform

ROOT = Path(__file__).resolve().parent
CHECKPOINT = 'a6cf79fb694de89726cc2f66866d0238f0fdc293c76c2abc08c48d904a0d6018'
V37 = '1e5c4fcde46be4a11a0916bf1c25665deec29db8e5ad760929d86033a432336e'
V44 = '15e867057994214162099cfda12a05dc753831ae2dbfe6dd2e55d61d47b3b32e'
V45_SOURCE = '32ee109ead33528fd3c037c9892e8c3e13d86188a198d6d39b278f54b7f4395b'

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

class Dataset:
    def __init__(self, checkpoint):
        raw = Path(checkpoint).read_bytes()
        require(sha(raw) == CHECKPOINT, 'checkpoint hash')
        self.z = zipfile.ZipFile(io.BytesIO(raw))
        a = self.z.read('FLOQUET_EXACT_V37.zip')
        b = self.z.read('FLOQUET_LEDGER_V44.zip')
        src = self.z.read('floquet_v45_colab.py')
        require((sha(a), sha(b), sha(src)) == (V37, V44, V45_SOURCE), 'input hashes')
        self.a, self.b = zipfile.ZipFile(io.BytesIO(a)), zipfile.ZipFile(io.BytesIO(b))
        self.data = json.loads(self.a.read('full.json'))
        require(self.data['status'] == 'NOMINAL_AND_RETURN_PASS' and
                len(self.data['records']) == 2400 and self.data['order'] == 24, 'dataset')
        require([r['k'] for r in self.data['records']] == list(range(2400)), 'indices')
        self.temp = tempfile.TemporaryDirectory(prefix='floquet-v47-')
        self.mod = types.ModuleType('pinned_v45')
        old = os.environ.get('FLOQUET_ROOT')
        os.environ['FLOQUET_ROOT'] = self.temp.name
        try:
            source = src.decode('utf-8').replace("d=json.loads(z.read('full.json'));", 'd=DATA;')
            exec(compile(source, 'pinned-v45', 'exec'), self.mod.__dict__)
        finally:
            if old is None:
                os.environ.pop('FLOQUET_ROOT', None)
            else:
                os.environ['FLOQUET_ROOT'] = old
        self.mod.DATA = self.data
        self.mod.OUT = Path(self.temp.name)
        self.core = (ROOT/'FloquetCore.lean').read_text(encoding='utf-8')
        self.wall = self.core.split('def wallR : Iv := ', 1)[1].splitlines()[0].strip()
        self.template = (ROOT/'root_statement.txt').read_text(encoding='utf-8').strip()

    def input_hash(self, k):
        return sha(canonical(self.data['records'][k]))

    def expected_statement(self, k):
        return self.template.replace('{L}', str(self.data['records'][k]['L_upper']))

    def generate(self, indices):
        indices = list(indices)
        require(len(set(indices)) == len(indices) and all(0 <= k < 2400 for k in indices), 'range')
        if not indices:
            return {}
        self.mod.PILOT = tuple(indices)
        paths = self.mod.generate45(self.a, self.b)
        result = {}
        for k, (path, _) in zip(indices, paths, strict=True):
            original = transform(path.read_text(encoding='utf-8'))
            require(core_from_pilot(original) == self.core, 'core mismatch')
            source = share(original, k, self.wall)
            require(statement(source, k) == self.expected_statement(k), 'weakened statement')
            result[k] = source
        return result

    def close(self):
        self.temp.cleanup()
