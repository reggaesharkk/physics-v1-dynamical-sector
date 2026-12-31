"""Test bounded compression, corruption detection and safe materialization."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import zlib

from compact_olean import MAX_BYTES, materialize, pack, unpack


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.raw = (b'Lean object test\0' * 300000) + bytes(range(256))
        self.obj = self.root/'test.olean'
        self.obj.write_bytes(self.raw)
        self.packed = self.root/'test.olean.zlib'
        self.sha, self.size = pack(self.obj, self.packed)

    def test_roundtrip(self):
        self.assertEqual(self.sha, hashlib.sha256(self.raw).hexdigest())
        self.assertEqual(self.size, len(self.raw))
        target = self.root/'materialized.olean'
        materialize(self.packed, target, self.sha, self.size)
        self.assertEqual(target.read_bytes(), self.raw)
        materialize(self.packed, target, self.sha, self.size)

    def test_corruption(self):
        original = self.packed.read_bytes()
        for bad in (original[:-3], original+b'trailing', zlib.compress(b'wrong')):
            self.packed.write_bytes(bad)
            with self.assertRaises((ValueError, zlib.error)):
                unpack(self.packed, self.sha, self.size)
        self.packed.write_bytes(original)
        for size in (0, self.size-1, self.size+1, MAX_BYTES+1):
            with self.assertRaises(ValueError):
                unpack(self.packed, self.sha, size)

    def test_no_overwrite(self):
        target = self.root/'existing.olean'
        target.write_bytes(b'keep')
        with self.assertRaises(ValueError):
            materialize(self.packed, target, self.sha, self.size)
        self.assertEqual(target.read_bytes(), b'keep')


if __name__ == '__main__':
    unittest.main()
