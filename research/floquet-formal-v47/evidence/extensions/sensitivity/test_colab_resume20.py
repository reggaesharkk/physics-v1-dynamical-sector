"""Exercise selection of alternate signed integer receipts for prior real steps."""
import base64
import json
from pathlib import Path
import tempfile
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from colab_split20 import select_previous_real_roots

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

class ResumeSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.key = Ed25519PrivateKey.generate()
        self.rows = self.base/'real'
        self.view = self.base/'view'
        (self.rows/'0007').mkdir(parents=True)
        (self.view/'0007').mkdir(parents=True)
        self.alt = self.base/'alternate'
        self.alt.mkdir()
        for name in ('Row0007.lean', 'lean.log', 'receipt.json'):
            (self.alt/name).write_text('alternate '+name, encoding='utf-8')
        self.write_receipt('alternate-hash')

    def write_receipt(self, root):
        payload = dict(status='accepted', binding=dict(index=7, root_receipt_sha256=root))
        signature = base64.b64encode(self.key.sign(canonical(payload))).decode()
        (self.rows/'0007/receipt.json').write_text(json.dumps(dict(payload=payload, signature=signature)))

    def select(self, folders=None, split=None):
        select_previous_real_roots(folders or [self.rows], 2400, split or set(), set(),
            {(7, 'alternate-hash'): self.alt}, self.view, self.key.public_key(), canonical)

    def test_selects_alternate(self):
        self.select()
        self.assertEqual((self.view/'0007/receipt.json').read_text(), 'alternate receipt.json')

    def test_rejects_forgery(self):
        path = self.rows/'0007/receipt.json'
        data = json.loads(path.read_text())
        data['payload']['binding']['root_receipt_sha256'] = 'forged'
        path.write_text(json.dumps(data))
        with self.assertRaises(InvalidSignature):
            self.select()

    def test_rejects_missing_binding(self):
        self.write_receipt('unknown')
        with self.assertRaises(ValueError):
            self.select()

    def test_rejects_duplicate(self):
        with self.assertRaises(ValueError):
            self.select([self.rows, self.rows])

    def test_published_step_is_skipped(self):
        self.select(split={7})
        self.assertEqual(list((self.view/'0007').iterdir()), [])

if __name__ == '__main__':
    unittest.main()
