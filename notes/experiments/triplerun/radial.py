from itertools import combinations
import json
from pathlib import Path

def triple(a):
    """All triples of maximal minimum gap for a=3d+1, in one chain."""
    if a<4 or a%3!=1:raise ValueError
    d=a//3
    v=(0,d,2*d)
    row=[v]
    for _ in range(d):
        for i in (2,1,0):
            w=list(v);w[i]+=1;v=tuple(w);row.append(v)
    return row

if __name__=='__main__':
    for a in range(4,101,3):
        row=triple(a)
        expected={(x,y,z) for x,y,z in combinations(range(a),3) if min(y-x,z-y,a+x-z)==a//3}
        assert set(row)==expected and len(row)==a
    print('verified maximal-gap chain for 4,7,...,100')
