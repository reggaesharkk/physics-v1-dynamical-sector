"""Split the V45 literal data into small declarations and use kernel reduction."""
import re

def parts(s):
    s = s.strip()
    if (s[0], s[-1]) not in [('[', ']'), ('⟨', '⟩')]:
        raise ValueError('expected list or constructor')
    s = s[1:-1]
    depth, start, out = 0, 0, []
    for i, c in enumerate(s):
        if c in '[(⟨':
            depth += 1
        elif c in '])⟩':
            depth -= 1
        elif c == ',' and depth == 0:
            out.append(s[start:i].strip())
            start = i+1
    if depth != 0:
        raise ValueError('unbalanced declaration')
    if s[start:].strip():
        out.append(s[start:].strip())
    return out

def chunk(name, typ, elems, size=4):
    if not elems:
        return f'def {name} : {typ} := []'
    lines, names = [], []
    for i in range(0, len(elems), size):
        n = f'{name}_part_{i//size}'
        names.append(n)
        lines.append(f'def {n} : {typ} := ['+', '.join(elems[i:i+size])+']')
    lines.append(f'def {name} : {typ} := '+' ++ '.join(names))
    return '\n'.join(lines)

def transform(s):
    s = s.replace('import Mathlib', 'import Std')
    s = s.replace('set_option maxRecDepth 100000', 'set_option maxRecDepth 1000')
    s = s.replace('set_option maxHeartbeats 0', 'set_option maxHeartbeats 20000000')
    s = s.replace('(|a.1|)', '(max a.1 (-a.1))').replace('(|a.2|)', '(max a.2 (-a.2))')
    s = s.replace(':= by decide', ':= by decide +kernel')
    for name in ['A', 'D', 'J']:
        def replace(m):
            fields = parts(m[1])
            if len(fields) != 9:
                raise ValueError('jet shape')
            lines, names = [], []
            for idx, (field, val) in enumerate(zip(
                    ['g', 'h', 'i', 'a', 'b', 'c', 'd', 'hd', 'j'], fields)):
                n = f'{name}_{field}'
                names.append(n)
                lines.append(chunk(n, 'List Mat' if idx == 8 else 'Vec', parts(val)))
            lines.append(f'def {name} : Jet := ⟨'+', '.join(names)+'⟩')
            return '\n'.join(lines)+'\n'
        s, count = re.subn(rf'(?ms)^def {name} : Jet := (.*?)(?=^def )', replace, s, count=1)
        if count != 1:
            raise ValueError('missing jet '+name)
    for name in ['V', 'W']:
        s, count = re.subn(rf'(?ms)^def {name} : List Mat := (.*?)(?=^def )',
            lambda m: chunk(name, 'List Mat', parts(m[1]))+'\n', s, count=1)
        if count != 1:
            raise ValueError('missing matrix list '+name)
    return s
