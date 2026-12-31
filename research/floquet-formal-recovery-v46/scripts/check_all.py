"""Independent dyadic arithmetic replay for V37 records. No Lean claims."""
import argparse
import hashlib
import json
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

S = 1 << 192

def require(ok, message):
    if not ok:
        raise ArithmeticError(message)

def ceil(a, b):
    return -((-a) // b)

def add(a, b):
    return (a[0]+b[0], a[1]+b[1])

def neg(a):
    return (-a[1], -a[0])

def sub(a, b):
    return add(a, neg(b))

def mul(a, b):
    p = [x*y for x in a for y in b]
    return (min(p)//S, ceil(max(p), S))

def divn(a, n):
    require(n > 0, 'nonpositive integer divisor')
    return (a[0]//n, ceil(a[1], n))

def divpos(a, b):
    require(0 < b[0] <= b[1], 'nonpositive interval divisor')
    return (min(x*S//y for x in a for y in b),
            max(ceil(x*S, y) for x in a for y in b))

def divide(a, b):
    require(b[0] <= b[1] and (b[0] > 0 or b[1] < 0), 'zero divisor')
    return (min(x*S//y for x in a for y in b),
            max(ceil(x*S, y) for x in a for y in b))

def q(n):
    return (n*S, n*S)

def point(n):
    return (n, n)

def mag(a):
    return max(abs(a[0]), abs(a[1]))

def exp_pos(k):
    require(k >= 0, 'negative exp input')
    n = 0
    while k > (S//2)*(1 << n):
        n += 1
        require(n <= 32, 'exp range')
    x = divn(point(k), 1 << n)
    term = total = q(1)
    for j in range(1, 49):
        term = divn(mul(term, x), j)
        total = add(total, term)
    tail = divn(mul(term, x), 49)
    result = (total[0], total[1]+2*tail[1])
    for _ in range(n):
        result = mul(result, result)
    return result

def tanh_point(k):
    if k < 0:
        return neg(tanh_point(-k))
    e = exp_pos(2*k)
    return divpos(sub(e, q(1)), add(e, q(1)))

def tanh(a):
    return (tanh_point(a[0])[0], tanh_point(a[1])[1])

def conv(a, b, k):
    r = q(0)
    for i in range(k+1):
        r = add(r, mul(a[i], b[k-i]))
    return r

def field(x, r):
    g, h, i = x
    hd = sub(mul(g, sub(q(2), h)), mul(r, tanh(h)))
    return [sub(mul(i, sub(q(1), g)), g), hd,
            sub(add(mul(mul(q(20), tanh(i)), hd), q(1)), i)]

def jet(x, n, r, variation):
    g, h, i = ([v] for v in x)
    a, b = [tanh(h[0])], [tanh(i[0])]
    c, d, hd, jac = [], [], [], []
    for k in range(n):
        t = q(int(k == 0))
        c.append(sub(t, conv(a, a, k)))
        d.append(sub(t, conv(b, b, k)))
        hd.append(sub(sub(mul(q(2), g[k]), conv(g, h, k)), mul(r, a[k])))
        if variation:
            jac.append([
                [sub(neg(t), i[k]), q(0), sub(t, g[k])],
                [sub(mul(q(2), t), h[k]), sub(neg(g[k]), mul(r, c[k])), q(0)],
                [mul(q(20), sub(mul(q(2), b[k]), conv(b, h, k))),
                 mul(q(-20), add(conv(b, g, k), mul(r, conv(b, c, k)))),
                 sub(mul(q(20), conv(d, hd, k)), t)]])
        g.append(divn(sub(sub(i[k], conv(i, g, k)), g[k]), k+1))
        h.append(divn(hd[k], k+1))
        i.append(divn(sub(add(mul(q(20), conv(b, hd, k)), t), i[k]), k+1))
        a.append(divn(conv(c, hd, k), k+1))
        z = q(0)
        for u in range(k+1):
            z = add(z, mul(mul(d[k-u], q(u+1)), i[u+1]))
        b.append(divn(z, k+1))
    return list(map(list, zip(g, h, i))), jac

def madd(a, b):
    return [[add(x, y) for x, y in zip(u, v)] for u, v in zip(a, b)]

def mm(a, b):
    out = []
    for row in a:
        line = []
        for col in zip(*b):
            acc = q(0)
            for x, y in zip(row, col):
                acc = add(acc, mul(x, y))
            line.append(acc)
        out.append(line)
    return out

def ms(a, h):
    return [[mul(x, h) for x in row] for row in a]

def md(a, n):
    return [[divn(x, n) for x in row] for row in a]

def eye():
    return [[q(int(i == j)) for j in range(3)] for i in range(3)]

def variation(j, initial):
    out = [initial]
    for k in range(len(j)):
        acc = [[q(0) for _ in range(3)] for _ in range(3)]
        for i in range(k+1):
            acc = madd(acc, mm(j[i], out[k-i]))
        out.append(md(acc, k+1))
    return out

def horner(a, h, matrix=False):
    result = a[-1]
    for v in reversed(a[:-1]):
        result = madd(v, ms(result, h)) if matrix else [
            add(x, mul(y, h)) for x, y in zip(v, result)]
    return result

def normalize(x):
    return json.loads(json.dumps(x))

def same(a, b, label):
    require(normalize(a) == normalize(b), label)

def check_record(a, h, r):
    k = a['k']
    x, center, tube = a['X'], a['center'], a['tube']
    f = field(tube, r)
    radii = a['tube_radii']
    same([v-mul(h, point(mag(g)))[1] for v, g in zip(radii, f)],
         a['tube_margins'], 'tube margins')
    require(min(a['tube_margins']) > 0, 'tube not strict')
    require(0 < tube[0][0] and tube[0][1] < S and 0 < tube[1][0]
            and tube[1][1] < 2*S and 0 < tube[2][0], 'interior')
    same([(u[0]-v, u[1]+v) for u, v in zip(x, radii)], tube, 'tube')
    ac, _ = jet(center, 24, r, False)
    dc, lj = jet(tube, 24, r, True)
    _, j = jet(x, 23, r, True)
    norm = max(sum(mag(v) for v in row) for row in lj[0])
    same(norm, a['L_upper'], 'Jacobian norm')
    z = mul(point(norm), h)
    ex = (exp_pos(z[0])[0], exp_pos(z[1])[1])
    same(ex[1], a['exp_upper'], 'exp upper')
    require(S <= ex[1] < 2*S, 'variational radius')
    e = madd(eye(), [[(S-ex[1], ex[1]-S) for _ in range(3)] for _ in range(3)])
    rem = variation(lj, e)[-1]
    u = horner(variation(j, eye())+[rem], h, True)
    end = horner(ac[:-1]+[dc[-1]], h)
    same(dc[-1], a['state_remainder'], 'state remainder')
    same(rem, a['variational_remainder'], 'variation remainder')
    same(u, a['U'], 'U')
    same(end, a['end'], 'end')
    return k

_DATA = None
def read_data():
    global _DATA
    if _DATA is None:
        with zipfile.ZipFile('work/history/FLOQUET_EXACT_V37.zip') as z:
            _DATA = json.loads(z.read('full.json'))
    return _DATA

def check_links(data):
    radius = data['radius'][1]
    box = [(-radius, radius), q(0), (-radius, radius)]
    def va(a, b):
        return [add(x, y) for x, y in zip(a, b)]
    def vs(a, b):
        return [sub(x, y) for x, y in zip(a, b)]
    def mv(a, b):
        out = []
        for row in a:
            acc = q(0)
            for x, y in zip(row, b):
                acc = add(acc, mul(x, y))
            out.append(acc)
        return out
    def midpoint(a):
        return ((a[0]+a[1])//2,)*2
    rows = data['records']
    require(len(rows) == 2400, 'row count')
    same(rows[0]['center'], list(map(midpoint, data['initial_Y'])), 'initial center')
    same(rows[0]['W'], eye(), 'initial W')
    same(rows[0]['dx'], vs(data['initial_Y'], rows[0]['center']), 'initial dx')
    for k, row in enumerate(rows):
        require(row['k'] == k, 'row order')
        same(row['X'], va(va(row['center'], mv(row['W'], box)), row['dx']), 'X link')
        nc = list(map(midpoint, row['end']))
        nw = mm(row['U'], row['W'])
        nd = va(mv(row['U'], row['dx']), vs(row['end'], nc))
        same(nc, row['next_center'], 'next center')
        same(nw, row['next_W'], 'next W')
        same(nd, row['next_dx'], 'next dx')
        if k+1 < len(rows):
            for current, following in [('next_center', 'center'),
                                       ('next_W', 'W'), ('next_dx', 'dx')]:
                same(row[current], rows[k+1][following], 'adjacent '+current)
        else:
            same(va(va(nc, mv(nw, box)), nd), data['final_box'], 'final box')
    return len(rows)

def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def check_return(data):
    def va(a, b):
        return [add(x, y) for x, y in zip(a, b)]
    def vs(a, b):
        return [sub(x, y) for x, y in zip(a, b)]
    def mv(a, b):
        out = []
        for row in a:
            acc = q(0)
            for x, y in zip(row, b):
                acc = add(acc, mul(x, y))
            out.append(acc)
        return out
    def mid(a):
        return ((a[0]+a[1])//2,)*2
    def msub(a, b):
        return [[sub(x, y) for x, y in zip(u, v)] for u, v in zip(a, b)]
    def norm(a):
        return max(sum(mag(x) for x in row) for row in a)
    row = data['records'][-1]
    center, w, dx = row['next_center'], row['next_W'], row['next_dx']
    radius, dt, r = data['radius'][1], data['cap'], data['wall_R']
    box = [(-radius, radius), q(0), (-radius, radius)]
    xend = va(center, dx)
    z = va(xend, mv(w, box))
    caprad = mul(q(100), dt)[1]
    tube = va(z, [(-caprad, caprad)]*3)
    fc = field(tube, r)
    require(0 < tube[0][0] and tube[0][1] < S and 0 < tube[1][0]
            and tube[1][1] < 2*S and 0 < tube[2][0] and fc[1][0] > 0,
            'cap domain')
    require(all(mul(dt, point(mag(v)))[1] < caprad for v in fc), 'cap exit')
    tau = divide(sub(q(1), z[1]), fc[1])
    require(mag(tau) < dt[0], 'cap time')
    _, j = jet(tube, 1, r, True)
    L = max(sum(mag(v) for v in row) for row in j[0])
    arg = mul(point(L), dt)
    ex = (exp_pos(arg[0])[0], exp_pos(arg[1])[1])
    vf = mm(madd(eye(), [[(S-ex[1], ex[1]-S) for _ in range(3)]
                          for _ in range(3)]), w)
    dp = [[sub(vf[a][b], divide(mul(fc[a], vf[1][b]), fc[1]))
           for b in (0, 2)] for a in (0, 2)]
    tc = divide(sub(q(1), xend[1]), fc[1])
    res = va(vs(xend, data['initial_Y']), [mul(v, tc) for v in fc])
    identity = [[q(1), q(0)], [q(0), q(1)]]
    j2 = msub(dp, identity)
    m = [[mid(v) for v in row] for row in j2]
    det = sub(mul(m[0][0], m[1][1]), mul(m[0][1], m[1][0]))
    c = [[mid(v) for v in row] for row in [
        [divide(m[1][1], det), divide(neg(m[0][1]), det)],
        [divide(neg(m[1][0]), det), divide(m[0][0], det)]]]
    cdet = sub(mul(c[0][0], c[1][1]), mul(c[0][1], c[1][0]))
    require(cdet[0] > 0 or cdet[1] < 0, 'preconditioner')
    l2 = msub(identity, mm(c, j2))
    image = va([neg(v) for v in mv(c, [res[0], res[2]])],
               mv(l2, [(-radius, radius)]*2))
    require(all(mag(v) < data['radius'][0] for v in image), 'Krawczyk')
    require(norm(l2) < S and norm(dp) < S//10, 'contraction')
    expected = dict(period=add(data['nominal_T'], tau), cap_tube=tube,
                    cap_field=fc, tau=tau, DP=dp, DP_row_norm_upper=norm(dp),
                    C=c, C_det=cdet, L2=l2, image=image)
    same(expected, data['return'], 'return certificate')
    return {'scope': 'integer return replay, conditional on ODE enclosure soundness',
            'DP_row_norm_upper': norm(dp), 'period': expected['period']}

def worker(job):
    start, stop, outdir = job
    target = Path(outdir)/f'{start:04d}-{stop:04d}.json'
    identity = dict(checker_sha256=file_hash(__file__),
                    input_sha256=file_hash('work/history/FLOQUET_EXACT_V37.zip'))
    if target.exists():
        old = json.loads(target.read_text())
        if (old.get('identity') == identity and old.get('start') == start
                and old.get('stop') == stop and old.get('accepted') == stop-start):
            print('RESUMED', start, stop, flush=True)
            return old
    data = read_data()
    h, r = data['h'], data['wall_R']
    same(r, divpos(q(1), mul(q(2), tanh(q(1)))), 'wall R')
    digest = hashlib.sha256()
    t = time.monotonic()
    for k in range(start, stop):
        a = data['records'][k]
        require(a['k'] == k, 'index')
        check_record(a, h, r)
        digest.update(json.dumps(a, sort_keys=True, separators=(',', ':')).encode())
    result = dict(start=start, stop=stop, accepted=stop-start, identity=identity,
                  seconds=round(time.monotonic()-t, 3), sha256=digest.hexdigest(),
                  scope='independent integer replay only')
    target.write_text(json.dumps(result, indent=2))
    print(result, flush=True)
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--stop', type=int, default=2400)
    p.add_argument('--size', type=int, default=50)
    p.add_argument('--workers', type=int, default=3)
    p.add_argument('--out', default='work/replay')
    args = p.parse_args()
    require(0 <= args.start < args.stop <= 2400 and args.size > 0, 'range')
    Path(args.out).mkdir(parents=True, exist_ok=True)
    print('LINKS', check_links(read_data()), flush=True)
    print('RETURN', check_return(read_data()), flush=True)
    jobs = [(i, min(i+args.size, args.stop), args.out)
            for i in range(args.start, args.stop, args.size)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(worker, jobs))
