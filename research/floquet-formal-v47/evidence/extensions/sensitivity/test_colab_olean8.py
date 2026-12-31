"""Exercise authenticated dependency-cache rejection with disposable data."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from colab_olean8 import LEAN, MATHLIB, validate_bundle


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


if __name__ == '__main__':
    unittest.main()
