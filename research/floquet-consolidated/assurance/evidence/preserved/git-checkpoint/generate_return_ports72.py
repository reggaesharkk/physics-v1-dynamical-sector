"""Byte-deterministic module ports for the four accepted analytical sources."""
from generate_sealed37 import port

SPECS = (
    ('return53-tests', 'SignedReturnJoint53b', 'SignedReturnJoint72', None),
    ('return54-tests', 'ReturnFloquet54', 'ReturnFloquet72', ('SignedReturnJoint53b', 'SignedReturnJoint72')),
    ('return55-tests', 'ReturnInterior55', 'ReturnInterior72', ('ReturnFloquet54', 'ReturnFloquet72')),
    ('ledger56-tests', 'ReturnLedger56', 'ReturnLedger72', ('ReturnInterior55', 'ReturnInterior72')),
)

def render(raw, previous):
    source = raw.decode('utf-8').replace('\r\n', '\n')
    if previous:
        old, new = previous
        needle = 'import ' + old + '\n'
        if source.count(needle) != 1: raise ValueError('Unexpected import')
        source = source.replace(needle, 'import ' + new + '\n', 1)
    return port(source)
