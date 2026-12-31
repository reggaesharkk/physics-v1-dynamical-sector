"""Adversarial checks for final source generation and receipt coverage."""
import base64
import json
import unittest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import generate_verified_attraction62 as attraction
import generate_verified_return57 as prior
from run_verified_return57 import authenticate_receipt, check_binding, check_coverage


class AttractionTests(unittest.TestCase):
    def test_exact_template_transformation(self):
        s = attraction.final()
        for new, old in (('AttractionShards62', 'ReturnLedger56'),
                         ('sectionAttractionConclusion', 'sectionPeriodicReturnSimpleConclusion'),
                         ('concrete_attraction_if_steps', 'concrete_return_if_steps'),
                         ('verified_floquet_attraction', 'verified_floquet_return')):
            s = s.replace(new, old)
        self.assertEqual(s, prior.final())

    def test_complete_group_dispatch(self):
        s = attraction.final()
        for g in range(12):
            self.assertEqual(s.count(f'import CertGroup{g*200:04d}\n'), 1)
            self.assertEqual(s.count(f'FloquetCertGroup.G{g*200:04d}.certs'), 1)

    def test_reject_missing_duplicate_or_reordered_indices(self):
        for groups in ([0], [0, 0], [2, 0], [0, 3], [False, 2]):
            with self.assertRaises(ValueError): check_coverage(groups, lambda _: 2, 0, 4)
        check_coverage([0, 2], lambda _: 2, 0, 4)

    def test_reject_altered_statement_binding(self):
        with self.assertRaises(ValueError): check_binding({'statement': 'changed'}, {'statement': 'original'})

    def test_reject_forged_resume_signature(self):
        key = Ed25519PrivateKey.generate()
        payload = {'status': 'accepted'}
        raw = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()
        doc = {'payload': payload, 'signature': base64.b64encode(key.sign(raw)).decode()}
        self.assertEqual(authenticate_receipt(json.dumps(doc).encode(), key.public_key()), payload)
        doc['payload']['status'] = 'forged'
        with self.assertRaises(InvalidSignature): authenticate_receipt(json.dumps(doc).encode(), key.public_key())


if __name__ == '__main__': unittest.main()
