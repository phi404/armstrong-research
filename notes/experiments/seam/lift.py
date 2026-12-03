"""Generate the real paths, including the deleted path on request."""
from math import gcd
from pathlib import Path
import json
from insertion_prev import insert

def read(name):
    return json.loads((Path(__file__).parent/'cert'/name).read_text())

def decode(a,u,v):
    marks=[-1]+sorted(set(range(a))-{a-1-i for i in u})+[a+i for i in v]
    return tuple(marks[i+1]-marks[i]-1 for i in range(len(marks)-2,-1,-1))

def parts(a,b):
    # Remove the position z=b-j-1 from the top b sites in turn.
    block=range(a-b,a)
    special=[tuple(i for i in block if i!=a-1-j) for j in range(b)]
    for F,path in insert(a,b):
        yield all(i==0 for i in F),[decode(a,tuple(v+i for i,v in enumerate(w)),special[j]) for w,j in path]
    tail=read(f'Y{a}_{b}.json')
    if tail:
        head=read(f'X{a}_{b}.json')
        for Y in tail:
            for H in head:
                yield False,[decode(a,v[:-1],Y[v[-1]]) for v in H]
