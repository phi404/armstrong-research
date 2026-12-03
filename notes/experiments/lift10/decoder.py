"""Reconstruct the unique oriented Armstrong ribbon through an original box point."""
from functools import cache
from itertools import combinations
from math import gcd
from pathlib import Path
import json
CERT=Path(__file__).resolve().parent/'cert'
def load(name):
    return json.loads((CERT/name).read_text())
@cache
def cuts(a):
    stops=[-1]+[s for s in range(1,(a-1)**2+1) if gcd(a,s)==1]
    return tuple((x+1,y) for x,y in zip(stops,stops[1:]))
@cache
def subsets(a,k):
    return tuple(combinations(range(a),k))
@cache
def ids(a,k):return {v:i for i,v in enumerate(subsets(a,k))}
def index_rows(paths):
    return {v:path for path in paths for v in path}
@cache
def cols(a,k):
    if k==1:return index_rows([tuple((i,) for i in range(a))])
    if k>a//2:
        def dual(s):return tuple(i for i in range(a) if i not in s)
        low=cols(a,a-k)
        return index_rows(tuple(dual(u) for u in reversed(row)) for row in set(low.values()))
    f=CERT/f'col{a}_{k}.json'
    if f.exists():return index_rows(tuple(map(tuple,row)) for row in load(f.name))
    return index_rows(tuple(tuple(u[:-1]) for u in row) for row in load(f'X{a}_{k}.json'))
@cache
def small(g):
    return index_rows(tuple(map(tuple,row)) for part in load(f'a{g}.json')['slices'] for row in part['ribbons'])
def coarse(y,g,p):
    a=len(y)
    start=next((i for i in range(g,a,g) if sum(y[i:i+g])%p),0)
    cells=y[start:start+g]
    base=tuple(g*(i//g) for i in cells)
    digits=tuple(i-j for i,j in zip(cells,base))
    row=small(g)[digits[1:]]
    layers=[]
    for tail in row:
        local=(sum(digits)-sum(tail),)+tail
        layers.append(y[:start]+tuple(i+j for i,j in zip(base,local))+y[start+g:])
    return tuple(layers)
def transform_bits(a,bits,mirror,complement):
    s=set(a-1-i if mirror else i for i in bits)
    return tuple(i for i in range(a) if (i in s)!=complement)
@cache
def template(a,k,word):
    choices=[]
    for mirror in (False,True):
        for complement in (False,True):
            other=tuple(a-2-i if mirror else i for i in word)
            if mirror!=complement:other=other[::-1]
            choices.append((a-k if complement else k,other,mirror,complement))
    m,w,mir,comp=min(choices)
    name='bridge_%d_%d_'%(a,m)+'-'.join(map(str,w))+'.json'
    return m,mir,comp,index_rows(tuple(row) for row in load(name))
def ribbon(x):
    a=len(x)+1
    if a not in (10,12,16) or any(v not in range(a) for v in x):raise ValueError('input')
    s=sum(x)
    _,h=next((l,h) for l,h in cuts(a) if l<=s<=h)
    full=(h-s,)+tuple(x)
    y=tuple(v//2 for v in full)
    bits=tuple(i for i,v in enumerate(full) if v%2)
    k=len(bits);g=gcd(a,k)
    if g==1:
        states=((y,b) for b in cols(a,k)[bits])
    else:
        layers=coarse(y,g,5 if a==10 else 3)
        word=tuple(next(i for i in range(a-1) if v[i]<u[i]) for u,v in zip(layers,layers[1:]))
        m,mir,comp,paths=template(a,k,word)
        rev=mir!=comp
        j=layers.index(y)
        canon=transform_bits(a,bits,mir,comp)
        blocks=subsets(a,m)
        row=paths[(g-1-j if rev else j)*len(blocks)+ids(a,m)[canon]]
        states=[]
        for n in (reversed(row) if rev else row):
            t,b=divmod(n,len(blocks))
            states.append((layers[g-1-t if rev else t],transform_bits(a,blocks[b],mir,comp)))
    return tuple(tuple(2*q[i]+(i in b) for i in range(1,a)) for q,b in states)
