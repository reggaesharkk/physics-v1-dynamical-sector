"""Complete the two exceptional four-row groups with individual certificates."""
def starts(block):
    return [k for k in range(1596, 1600) if k//50 == block] + [k for k in range(2396, 2400) if k//50 == block]

def width(first):
    if first not in (1599, 2399):
        raise ValueError('outside remaining pilot gaps')
    return 1

def chunk(first, rows, templates):
    import generate_chunk33 as g
    old = g.WIDTH
    try:
        g.WIDTH = width(first)
        return g.render(first, rows, templates)
    finally:
        g.WIDTH = old
