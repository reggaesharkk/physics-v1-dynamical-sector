"""Generate the unconditional attracting-return theorem using the sealed groups."""
import generate_verified_return57 as prior


def final():
    source = prior.final()
    replacements = {
        'import ReturnLedger56': 'import AttractionShards62',
        'sectionPeriodicReturnSimpleConclusion': 'sectionAttractionConclusion',
        'concrete_return_if_steps': 'concrete_attraction_if_steps',
        'verified_floquet_return': 'verified_floquet_attraction',
    }
    for old, new in replacements.items():
        if old not in source: raise ValueError('missing template ' + old)
        source = source.replace(old, new)
    return source


if __name__ == '__main__': print(final(), end='')
