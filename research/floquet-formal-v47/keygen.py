"""Create a new signing identity. Never commit the private key."""
import argparse
import base64
import json
import os
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

p = argparse.ArgumentParser()
p.add_argument('--private', type=Path, required=True)
p.add_argument('--policy', type=Path, required=True)
a = p.parse_args()
if a.private.resolve().is_relative_to(a.policy.resolve().parent):
    raise SystemExit('Private key must be outside the published package')
if a.private.exists() or a.policy.exists():
    raise SystemExit('Refusing to overwrite an existing identity')
key = Ed25519PrivateKey.generate()
raw = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
                        serialization.NoEncryption())
pub = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
a.private.parent.mkdir(parents=True, exist_ok=True)
fd = os.open(a.private, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'wb') as f:
    f.write(raw)
a.policy.write_text(json.dumps(dict(schema=1, algorithm='Ed25519',
    public_key=base64.b64encode(pub).decode()), indent=2)+'\n', encoding='utf-8')
print('Created private signing key and public policy. Keep the key private.')
