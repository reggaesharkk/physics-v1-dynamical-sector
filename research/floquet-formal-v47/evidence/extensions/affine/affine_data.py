"""Check only the V37 affine bookkeeping, without replaying integration."""
import ast
import hashlib
import json
import re

S = 1 << 192


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()


def interval(x):
    require(isinstance(x, (tuple, list)) and len(x) == 2 and
            all(type(v) is int for v in x) and x[0] <= x[1], 'invalid interval')
    return tuple(x)


def vector(x):
    require(isinstance(x, (tuple, list)) and len(x) == 3, 'invalid vector')
    return tuple(interval(v) for v in x)


def matrix(x):
    require(isinstance(x, (tuple, list)) and len(x) == 3, 'invalid matrix')
    return tuple(vector(v) for v in x)


def add(a, b):
    return a[0]+b[0], a[1]+b[1]


def sub(a, b):
    return a[0]-b[1], a[1]-b[0]


def mul(a, b):
    p = [x*y for x in a for y in b]
    return min(p)//S, -((-max(p))//S)


def va(a, b):
    return tuple(add(x, y) for x, y in zip(a, b, strict=True))


def vs(a, b):
    return tuple(sub(x, y) for x, y in zip(a, b, strict=True))


def dot(a, b):
    out = (0, 0)
    for x, y in zip(a, b, strict=True):
        out = add(out, mul(x, y))
    return out


def mv(a, b):
    return tuple(dot(row, b) for row in a)


def mm(a, b):
    return tuple(tuple(dot(row, col) for col in zip(*b, strict=True)) for row in a)


def mid(a):
    m = (a[0]+a[1])//2
    return m, m


def identity():
    return tuple(tuple((S*int(i == j),)*2 for j in range(3)) for i in range(3))


def root_literal(source, name, shape):
    matches = re.findall(r'(?m)^def '+re.escape(name)+r' : (?:Vec|Mat) := (.+)$', source)
    require(len(matches) == 1, 'missing or duplicate root literal '+name)
    return shape(ast.literal_eval(matches[0].strip()))


def check_record(data, k, previous=None):
    row = data['records'][k]
    require(row['k'] == k, 'index')
    c, w, d, x = (vector(row[n]) if n != 'W' else matrix(row[n])
                  for n in ('center', 'W', 'dx', 'X'))
    u, e = matrix(row['U']), vector(row['end'])
    nc, nw, nd = vector(row['next_center']), matrix(row['next_W']), vector(row['next_dx'])
    radius = interval(data['radius'])[1]
    require(radius >= 0, 'negative radius')
    b = ((-radius, radius), (0, 0), (-radius, radius))
    require(x == va(va(c, mv(w, b)), d), f'{k}: state representation')
    require(nc == tuple(map(mid, e)), f'{k}: midpoint')
    require(nw == mm(u, w), f'{k}: matrix recurrence')
    require(nd == va(mv(u, d), vs(e, nc)), f'{k}: offset recurrence')
    if k == 0:
        y = vector(data['initial_Y'])
        require(c == tuple(map(mid, y)) and w == identity() and d == vs(y, c),
                'initial representation')
    if previous is not None:
        require((c, w, d) == previous, f'{k}: discontinuity')
    return (nc, nw, nd)


def check_roots(data, k, source):
    row = data['records'][k]
    for name, field, shape in (('center', 'center', vector), ('X', 'X', vector),
                               ('expectedEnd', 'end', vector), ('expectedU', 'U', matrix)):
        require(root_literal(source, name, shape) == shape(row[field]), f'{k}: root {name}')


def check_all(data):
    require(data['bits'] == 192 and len(data['records']) == 2400 and
            data['nominal_steps'] == 2400, 'configuration')
    prev = None
    digest = hashlib.sha256()
    for k in range(2400):
        prev = check_record(data, k, prev)
        digest.update(canonical(prev)+b'\n')
    c, w, d = prev
    radius = interval(data['radius'])[1]
    b = ((-radius, radius), (0, 0), (-radius, radius))
    require(vector(data['final_box']) == va(va(c, mv(w, b)), d), 'final representation')
    return digest.hexdigest()


if __name__ == '__main__':
    import argparse
    from generate import Dataset
    p = argparse.ArgumentParser()
    p.add_argument('--checkpoint', required=True)
    a = p.parse_args()
    ds = Dataset(a.checkpoint)
    try:
        print('AFFINE_BOOKKEEPING', 2400, check_all(ds.data))
    finally:
        ds.close()
