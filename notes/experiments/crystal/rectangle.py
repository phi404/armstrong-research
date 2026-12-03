"""Uniform short-ribbon tiling of rectangles via binary blocks. No solver."""
from itertools import combinations
from math import comb
from transfer import load_columns
import json,random

def path(s,n,p,columns):
    full=n//p
    for j in range(full):
        local=tuple(x-j*p for x in s if j*p<=x<(j+1)*p)
        if 0<len(local)<p:
            others=tuple(x for x in s if not j*p<=x<(j+1)*p)
            return [tuple(sorted(others+tuple(j*p+t for t in row))) for row in columns[len(local)][local]]
    raise ValueError('no partial full block')

def test(p,n,k,cols):
    if k%p<=n%p:raise ValueError('outside theorem')
    whole=comb(n,k)<100000
    rng=random.Random(n*k)
    candidates=combinations(range(n),k) if whole else (tuple(sorted(rng.sample(range(n),k))) for _ in range(1000))
    seen=set();tested=0
    for v in candidates:
        if whole and v in seen:continue
        seq=path(v,n,p,cols)
        if len(seq)!=p or v not in seq:raise ValueError('inclusion')
        for i,u in enumerate(seq):
            if tuple(sorted(set(u)))!=u or not 0<=u[0]<=u[-1]<n or path(u,n,p,cols)!=seq:raise ValueError('state')
            if i and sorted(y-x for x,y in zip(seq[i-1],u))!=[0]*(k-1)+[1]:raise ValueError('edge')
            if whole:
                if u in seen:raise ValueError('duplicate')
                seen.add(u)
        tested+=1
    if whole and len(seen)!=comb(n,k):raise ValueError('missing')
    return dict(p=p,n=n,k=k,points=comb(n,k),full=whole,checked_paths=tested)

if __name__=='__main__':
    for p,folder in [(7,'cert'),(11,'col11'),(13,'col13')]:
        cols=load_columns(p,folder)
        for n,k in [(p+1,3),(2*p,p+1),(3*p+2,p+3),(8*p+1,4*p+2)]:
            print(json.dumps(test(p,n,k,cols)))
