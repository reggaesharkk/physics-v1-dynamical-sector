"""Small hostile controls for the evidence verifier."""
import base64
import json
import unittest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import verify_consolidated as v
import git_provenance as gp

class Controls(unittest.TestCase):
    def test_valid_signature(self):
        k=Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
        p={"index":0,"status":"accepted"}
        raw=json.dumps({"payload":p,"signature":base64.b64encode(k.sign(v.canon(p))).decode()}).encode()
        self.assertEqual(v.signed(raw,k.public_key()),p)
    def test_tampered_signature(self):
        k=Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
        p={"index":0,"status":"accepted"}
        doc={"payload":p,"signature":base64.b64encode(k.sign(v.canon(p))).decode()}
        doc["payload"]["index"]=1
        with self.assertRaises(InvalidSignature):v.signed(json.dumps(doc).encode(),k.public_key())
    def test_unexpected_axiom(self):
        with self.assertRaises(ValueError):v.permitted(["Classical.choice","sorryAx"])
    def test_missing_node(self):
        with self.assertRaises(ValueError):v.validate_names(["A"],["A","B"])
    def test_duplicate_node(self):
        with self.assertRaises(ValueError):v.validate_names(["A","A"],["A"])
    def test_wrong_node(self):
        with self.assertRaises(ValueError):v.validate_names(["A","C"],["A","B"])
    def test_git_commit_tamper(self):
        snap=v.read_json(gp.SNAPSHOT); index=v.read_json(gp.INDEX)
        snap["commit_base64"]=base64.b64encode(b"tampered").decode()
        with self.assertRaisesRegex(ValueError,"Git commit hash"):
            gp.verify_snapshot(snap,index,lambda p: None)
    def test_git_tree_tamper(self):
        snap=v.read_json(gp.SNAPSHOT); index=v.read_json(gp.INDEX)
        oid=next(iter(snap["trees_base64"]))
        snap["trees_base64"][oid]=base64.b64encode(b"tampered").decode()
        with self.assertRaisesRegex(ValueError,"Git tree hash"):
            gp.verify_snapshot(snap,index,lambda p: None)
    def test_git_blob_substitution(self):
        snap=v.read_json(gp.SNAPSHOT); index=v.read_json(gp.INDEX)
        entry=next(iter(index["files"].values())); entry["git_blob"]="0"*40
        with self.assertRaisesRegex(ValueError,"Git blob hash"):
            gp.verify_snapshot(snap,index,lambda p: None)
    def test_path_traversal(self):
        with self.assertRaises(ValueError):v.path_from_repo("../outside")
    def test_absolute_path(self):
        with self.assertRaises(ValueError):v.path_from_repo("/outside")

if __name__=="__main__":unittest.main()
