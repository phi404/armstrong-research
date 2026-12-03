"""Check local factors without the generator, SAT or archived input directories."""
from pathlib import Path
from itertools import combinations,product
from math import gcd,comb
import json
def data(n):return json.loads((Path('cert')/n).read_text())
def check_file(name,vs,L):
    for row in data(name):
        if len(row)!=L:raise ValueError(name)
        for i,v in enumerate(row):
            if not all(type(x)==int for x in v):raise ValueError('type')
            vs.remove(tuple(v))
            if i:
                delta=[x-y for x,y in zip(v,row[i-1])]
                if min(delta)<0 or sum(delta)!=1:raise ValueError('edge')
    if vs:raise ValueError('coverage')
def run(a,l,h):
    boundary=l==a
    total=removed=0
    for b in range(2,min(a,h)+1):
        g=gcd(a,b)
        vs={v for s in range(l,h+1) for w in combinations(range(s-2),b-2) for v in [w+(s-2,)]}
        total+=len(vs)*comb(a,b)
        if boundary:
            for v in combinations(range(a-b,a),b-1):vs.remove(v)
            removed+=a
        check_file(f'Y{a}_{b}.json' if boundary else f'O{a}_{l}_{h}_{b}.json',vs.copy(),g)
        if vs:
            xs={v+(j,) for v in combinations(range(a),b) for j in range(g)}
            check_file(f'X{a}_{b}.json',xs,a)
    correct=sum(comb(s+a-2,a-2) for s in range(l,h+1))-a*(a-1)*int(boundary)
    if total-removed!=correct:raise ValueError('count')
    print(a,l,h,correct,correct//a)
if __name__=='__main__':
    for a in (10,11,12,13):run(a,a,a+1)
    for l,h in [(2,5),(6,7),(8,11)]:run(12,l,h)
