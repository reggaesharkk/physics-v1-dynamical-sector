"""Adversarial tests for the final verifier. These tests do not run Lean."""
import base64
import copy
import json
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from generate_wide50 import starts, width
from run_verified_return57 import authenticate_receipt, check_binding, check_coverage

def canonical(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()

class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.binding = dict(source_sha256='a'*64, generator_sha256='b'*64, dependencies_sha256='c'*64,
            roots=['Exact.statement'], inputs=[dict(index=250, statement_sha256='d'*64, input_row_sha256='e'*64)])

    def sign(self, payload):
        return canonical(dict(payload=payload, signature=base64.b64encode(self.key.sign(canonical(payload))).decode()))

    def test_valid_signature(self):
        self.assertEqual(authenticate_receipt(self.sign(self.binding), self.key.public_key()), self.binding)

    def test_forged_signature(self):
        doc = json.loads(self.sign(self.binding)); doc['payload']['roots'] = ['Weakened.statement']
        with self.assertRaises(InvalidSignature): authenticate_receipt(canonical(doc), self.key.public_key())

    def test_wrong_signer(self):
        with self.assertRaises(InvalidSignature):
            authenticate_receipt(self.sign(self.binding), Ed25519PrivateKey.generate().public_key())

    def test_changed_signed_bindings(self):
        for field in ('source_sha256', 'generator_sha256', 'dependencies_sha256', 'roots', 'inputs'):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.binding)
                changed[field] = 'altered'
                actual = authenticate_receipt(self.sign(changed), self.key.public_key())
                with self.assertRaises(ValueError): check_binding(actual, self.binding)

    def test_coverage_and_mutations(self):
        groups = [k for b in range(5, 48) for k in starts(b)]
        check_coverage(groups, width, 250, 2400)
        for changed in (groups[1:], groups + groups[:1], groups[:2] + groups[3:], list(reversed(groups))):
            with self.subTest(length=len(changed)), self.assertRaises(ValueError):
                check_coverage(changed, width, 250, 2400)

    def test_malformed_envelope(self):
        doc = json.loads(self.sign(self.binding)); doc['extra'] = True
        with self.assertRaises(ValueError): authenticate_receipt(canonical(doc), self.key.public_key())

if __name__ == '__main__': unittest.main()
