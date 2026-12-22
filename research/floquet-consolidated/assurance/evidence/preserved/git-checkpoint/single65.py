"""Use the pinned chunk renderer for individual gaps next to historical pilots."""
def starts(block):
    return [k for k in (1596,1597,1598,2396,2397,2398) if k//50==block]
def width(first):
    if first not in starts(first//50):raise ValueError('outside pilot gap')
    return 1
def chunk(first,rows,templates):
    import generate_chunk33 as g
    old=g.WIDTH
    try:
        g.WIDTH=width(first)
        return g.render(first,rows,templates)
    finally:g.WIDTH=old
