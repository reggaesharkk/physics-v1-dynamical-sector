# Resuming the Floquet evidence

`colab_split20.py` verifies the published root, shard and split receipts before
running any missing work. Its `--check-only` mode performs the historical
checks without a signing key or a Lean rebuild.

Previous integer rows may be supplied with repeated `--previous-rows` options.
To reuse a prior split campaign, supply its `real/rows` directory using
`--previous-real-rows` and its dependency manifest using
`--previous-dependencies` when the manifest differs from the current one.
Supply the corresponding integer rows as well. The adapter selects the exact
signed integer receipt bound by each prior real step after verifying published
shards. The split runner checks the complete source, statement, input,
dependency and signature bindings before accepting a prior step. Missing
bindings, duplicates and forged signatures fail closed.

Keep output directories private and use one runtime per output directory. The
published evidence contains source and signed receipts. Compiled objects and
the signing key remain private. The five selection tests can be run with
`python -B -OO test_colab_resume20.py -v`.

The historical check-only run used the pinned evidence at commit
`7e447358f8aaa0d4deda08859f9701256f440716`. A full Colab runtime run remains
to be performed. The e=20 and epsilon=0.43 campaigns remain separate.
