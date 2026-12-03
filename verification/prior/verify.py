"""Standalone witness checker. Python 3, standard library only.

Usage: python verify.py certificates/a6.json
It never imports the graph generator or calls a SAT solver.
"""
import argparse
from itertools import accumulate, product
import json
from math import gcd
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tilted(point):
    return tuple(reversed(tuple(accumulate(reversed(point)))))


def verify(document, expected_a, distinct_directions=False):
    a = expected_a
    require(type(a) is int and a >= 2, 'invalid a')
    require(type(document) is dict and set(document) == {'a','slices'},
            'expected a and slices')
    require(type(document['a']) is int and document['a'] == a, 'wrong parameter')
    slices = document['slices']
    require(type(slices) is list, 'slices must be a list')
    ends = [i for i in range(1,(a-1)**2+1) if gcd(i,a)==1]
    require(len(slices) == len(ends), 'missing or extra slices')
    box = set(product(range(a),repeat=a-1))
    seen = set()
    counts = []
    lo = 0
    for hi, section in zip(ends,slices):
        require(type(section) is dict and set(section)=={'lo','hi','ribbons'},
                'invalid slice record')
        require(type(section['lo']) is int and type(section['hi']) is int and
                (section['lo'], section['hi']) == (lo,hi), 'wrong cut')
        expected = {x for x in box if lo <= sum(x) <= hi}
        local = set()
        ribbons = section['ribbons']
        require(type(ribbons) is list, 'ribbons must be a list')
        for i, ribbon in enumerate(ribbons):
            tag = f'a={a}, slice [{lo},{hi}], ribbon {i}'
            require(type(ribbon) is list and len(ribbon) == a, tag+': length')
            prev = None
            directions = []
            for p in ribbon:
                require(type(p) is list and len(p)==a-1 and
                        all(type(t) is int for t in p), tag+': coordinates')
                x = tuple(p)
                require(x in expected, tag+': outside box or slice')
                require(x not in local and x not in seen, tag+': duplicate')
                local.add(x)
                y = tilted(x)
                if prev is not None:
                    delta = [v-u for u,v in zip(prev,y)]
                    require(min(delta)>=0 and sum(delta)==1, tag+': not a cover')
                    directions.append(delta.index(1))
                prev = y
            if distinct_directions:
                require(sorted(directions)==list(range(a-1)),tag+': repeated direction')
        require(local == expected, f'slice [{lo},{hi}] is incomplete')
        seen.update(local)
        counts.append((lo,hi,len(local),len(ribbons)))
        lo = hi+1
    require(seen==box, 'incomplete fundamental box')
    return counts


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('witness',type=Path)
    parser.add_argument('--a',type=int,default=6)
    parser.add_argument('--distinct-directions',action='store_true')
    opt = parser.parse_args()
    result = verify(json.loads(opt.witness.read_text(encoding='utf-8')),opt.a,
                    opt.distinct_directions)
    for lo,hi,n,k in result:
        print(f'[{lo},{hi}] {n} points, {k} ribbons')
    print(f'PASS a={opt.a}: {sum(r[2] for r in result)} points, '
          f'{sum(r[3] for r in result)} ribbons, {len(result)} slices')
    if opt.distinct_directions:
        print('PASS each ribbon uses all tilted coordinate directions exactly once')
