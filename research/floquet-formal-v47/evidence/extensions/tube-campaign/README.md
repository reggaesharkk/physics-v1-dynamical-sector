# V47 campaign snapshot

The snapshot contains 852 accepted root records, including all four original pilots.
It adds 479 roots to the previous 373. The 17 signed tube shards cover indices 0–849.
Every root and shard has a kernel exit of zero. The remaining 1,548 root checks and
31 tube shards are pending. The private checkpoint remains unpublished.

The runner verifies the private checkpoint hash, root signatures and exact statements,
then regenerates the shard source before accepting a signed receipt. It records the
toolchain, source, generator, chunker, statement, input, log and dependency hashes.
The negative controls in `resume-tests.log` were executed against isolated copies.

From the repository root, supply local private paths through environment variables.
Use the `run` action with a signing key to create missing shards and `verify` to check
existing ones. The step directory is `evidence/extensions/steps`. The rows directory is
`evidence/rows`. Use `--first 0 --end 17` for this snapshot. Full coverage requires
`--first 0 --end 48` after all roots are present. No arithmetic replay is performed.

The maximum sampled root working set was 822820864 bytes.
Median root time was 43.453 seconds and the maximum was
49.969 seconds. These are local measurements.
