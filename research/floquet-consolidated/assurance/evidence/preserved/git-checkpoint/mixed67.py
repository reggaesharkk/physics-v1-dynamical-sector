"""Preserve the wide shard statement with single certificates at two pilot gaps."""
def shard(block):
    import generate_wide50 as wide
    source = wide.shard(block)
    if block not in (31, 47):
        return source
    first = 1596 if block == 31 else 2396
    old = f'import WideChunk{first:04d}'
    if source.count(old) != 1:
        raise ValueError('missing wide import')
    source = source.replace(old, '\n'.join(f'import Single{k:04d}' for k in range(first, first+4)))
    for k in range(first, first+4):
        old = f'FloquetConcreteChunk.C{first:04d}.certificate_{k:04d}'
        if source.count(old) != 1:
            raise ValueError('missing certificate')
        source = source.replace(old, f'FloquetConcreteChunk.C{k:04d}.certificate_{k:04d}')
    return source
