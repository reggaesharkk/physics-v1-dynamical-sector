"""Adversarial checks against an accepted receipt. No kernel replay is required."""
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
import campaign as c
from prepare_resume import prepare


class ReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ds = c.Dataset(os.environ['FLOQUET_CHECKPOINT'])
        cls.row = Path(os.environ['FLOQUET_RECEIPT_DIR']) / 'rows' / '0000'
        cls.tc = json.loads((cls.row/'receipt.json').read_text(encoding='utf-8'))['payload']['binding']['toolchain']
        policy = json.loads((c.ROOT/'policy.json').read_text(encoding='utf-8'))
        cls.pub = Ed25519PublicKey.from_public_bytes(c.un64(policy['public_key']))

    @classmethod
    def tearDownClass(cls):
        cls.ds.close()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.row_copy = self.root/'row'
        shutil.copytree(self.row, self.row_copy)

    def tearDown(self):
        self.tmp.cleanup()

    def verify(self, index=0):
        return c.verify_record(self.row_copy, self.ds, index, self.tc, self.pub)

    def test_valid(self):
        self.assertEqual(self.verify()['binding']['index'], 0)

    def test_forged_signature(self):
        p = self.row_copy/'receipt.json'
        r = json.loads(p.read_text(encoding='utf-8'))
        r['payload']['seconds'] += 1
        p.write_text(json.dumps(r), encoding='utf-8')
        with self.assertRaises(InvalidSignature):
            self.verify()

    def test_altered_source(self):
        p = self.row_copy/'Row0000.lean'
        p.write_bytes(p.read_bytes() + b'\n-- changed\n')
        with self.assertRaises(ValueError):
            self.verify()

    def test_altered_log(self):
        p = self.row_copy/'lean.log'
        p.write_bytes(p.read_bytes() + b'\nchanged\n')
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_index_or_missing_file(self):
        with self.assertRaises(ValueError):
            self.verify(1)
        (self.row_copy/'receipt.json').unlink()
        with self.assertRaises(ValueError):
            self.verify()

    def test_duplicate_extra_file(self):
        (self.row_copy/'Row0001.lean').write_bytes(b'')
        with self.assertRaises(ValueError):
            self.verify()

    def test_weakened_statement(self):
        source = (self.row_copy/'Row0000.lean').read_text(encoding='utf-8')
        start = source.index('theorem pilot_0_pass :')
        end = source.index(' :=', start)
        weak = source[:start] + 'theorem pilot_0_pass : True' + source[end:]
        with self.assertRaisesRegex(ValueError, 'weakened theorem'):
            c.bindings(self.ds, 0, weak, self.tc)

    def test_untrusted_checkpoint(self):
        p = self.root/'bad.zip'
        p.write_bytes(b'altered')
        with self.assertRaisesRegex(ValueError, 'checkpoint hash'):
            c.Dataset(p)

    def test_interrupted_rows_are_preserved(self):
        rows = self.root/'rows'
        shutil.copytree(self.row, rows/'0000')
        (rows/'0001').mkdir()
        (rows/'0001'/'.partial-test').write_bytes(b'unfinished')
        self.assertEqual(prepare(self.root), 1)
        self.assertTrue((rows/'0000'/'receipt.json').exists())
        self.assertFalse((rows/'0001').exists())
        self.assertEqual(len(list((self.root/'interrupted').glob('0001-*'))), 1)
        self.assertEqual(prepare(self.root), 0)

    def test_failure_receipts_never_resume_as_success(self):
        source = (self.row_copy/'Row0000.lean').read_text(encoding='utf-8')
        key = Ed25519PrivateKey.generate()
        for status in ('timeout', 'memory_limit', 'error'):
            def failed(exe, name, build, log, timeout, memory):
                log.write_bytes(b'simulated kernel failure\n')
                return dict(status=status, exit_code=1, seconds=1.0, peak_working_set_bytes=100)
            with patch.object(c, 'execute', failed), contextlib.redirect_stdout(io.StringIO()):
                self.assertFalse(c.run_one(0, source, self.ds, self.tc, key, self.root,
                                           self.root, 'lean', 1, 1, '0'*64))
        self.assertFalse((self.root/'rows'/'0000').exists())
        failures = list((self.root/'failures'/'0000').glob('*/failure.json'))
        self.assertEqual(len(failures), 3)
        statuses = set()
        for path in failures:
            record = json.loads(path.read_text(encoding='utf-8'))
            key.public_key().verify(c.un64(record['signature']), c.canonical(record['payload']))
            statuses.add(record['payload']['status'])
        self.assertEqual(statuses, {'timeout', 'memory_limit', 'error'})


if __name__ == '__main__':
    unittest.main()
