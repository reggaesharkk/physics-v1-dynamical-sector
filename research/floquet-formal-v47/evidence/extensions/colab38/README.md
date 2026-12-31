# Colab resume authentication

`FloquetV47m.ipynb` pins commit `03d67149ed68836401b934341de8e69d2b02e04c`.
Before resume or verification, it derives the public key from the private key
in the user's Drive and compares every saved public key to that value. A
substituted public key and a missing private key in verification mode are rejected.

The notebook's Python cells passed AST parsing. All pinned helper hashes were
checked against the specified Git commit. Isolated tests accepted the matching
key and rejected substituted and missing keys. A live Colab runtime was not used.
The earlier notebook remains available as historical evidence.
