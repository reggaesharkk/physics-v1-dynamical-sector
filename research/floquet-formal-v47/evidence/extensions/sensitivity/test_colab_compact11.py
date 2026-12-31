"""Exercise authenticated dependency-cache rejection with disposable data."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from colab_compact11 import LEAN, MATHLIB, validate_bundle, legacy_prefix, check_compact_indices


class BundleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bundle = self.root/'bundle'
        self.bundle.mkdir()
        self.key = Ed25519PrivateKey.generate()
        self.commit = 'a'*40
        src = self.root/'Example.lean'
        src.write_text('example : True := True.intro\n', encoding='utf-8')
        obj = self.bundle/'Example.olean'
        obj.write_bytes(b'test object')
        self.plan = [('Example', src, '')]
        sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
        modules = [dict(module='Example', source_sha256=sha(src), olean_sha256=sha(obj))]
        report = dict(commit=self.commit, lean=LEAN, mathlib=MATHLIB, modules=modules)
        (self.bundle/'build-report.json').write_text(json.dumps(report), encoding='utf-8')
        manifest = dict(version=1, source_commit=self.commit, lean_git=LEAN, mathlib_git=MATHLIB,
                        origin='fresh_build_report', build_report_sha256=sha(self.bundle/'build-report.json'),
                        modules=modules)
        raw = json.dumps(manifest).encode()
        (self.bundle/'dependencies.json').write_bytes(raw)
        (self.bundle/'dependencies.sig').write_bytes(self.key.sign(raw))

    def validate(self):
        return validate_bundle(self.bundle, self.commit, self.plan, self.key.public_key())

    def test_valid(self):
        self.assertEqual(len(self.validate()), 64)

    def test_corruption(self):
        for name in ('dependencies.sig', 'dependencies.json', 'build-report.json', 'Example.olean'):
            with self.subTest(name=name):
                path = self.bundle/name
                original = path.read_bytes()
                path.write_bytes(original+b'changed')
                with self.assertRaises(Exception):
                    self.validate()
                path.write_bytes(original)
        (self.bundle/'unexpected.olean').write_bytes(b'extra')
        with self.assertRaises(ValueError):
            self.validate()

    def test_changed_identity(self):
        self.commit = 'b'*40
        with self.assertRaises(ValueError):
            self.validate()

    def test_legacy_and_compact_indices(self):
        legacy = self.root/'legacy'
        self.assertEqual(legacy_prefix(legacy), 0)
        rows = legacy/'rows'
        (rows/'0000').mkdir(parents=True)
        (rows/'0001').mkdir()
        self.assertEqual(legacy_prefix(legacy), 2)
        (rows/'0003').mkdir()
        with self.assertRaises(ValueError):
            legacy_prefix(legacy)
        compact = self.root/'compact'/'rows'
        (compact/'0002').mkdir(parents=True)
        check_compact_indices(compact, 2)
        (compact/'0001').mkdir()
        with self.assertRaises(ValueError):
            check_compact_indices(compact, 2)


if __name__ == '__main__':
    unittest.main()
