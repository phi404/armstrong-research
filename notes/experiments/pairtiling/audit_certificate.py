"""Verify explicit certificates in original coordinates. No search or generator imports."""
import json,sys
from math import gcd
from itertools import combinations_with_replacement
from pathlib import Path

def audit(a,data):
    ends=[-1]+[s for s in range(1,(a-1)**2+1) if gcd(a,s)==1]
    intervals={(u+1,v) for u,v in zip(ends,ends[1:])}
    wanted=set()
    for degree in (0,1,2):
        for multiset in combinations_with_replacement(range(1,a-1),degree):
            for first in range(a):
                w=[first]+[0]*(a-2)
                for j in multiset:w[j]+=1
                wanted.add(tuple(w))
    size=len(wanted)
    for row in data:
        low,high=row['interval']
        if (low,high) not in intervals or len(row['path'])!=a:raise ValueError('interval or length')
        old=None
        for x in row['path']:
            if any(type(v)!=int for v in x) or not low<=sum(x)<=high:raise ValueError('coordinate')
            wanted.remove(tuple(x))
            if old is not None:
                diff=[v-w for v,w in zip(x,old)]
                if diff!=[1]+[0]*(a-2):
                    j=diff.index(-1)
                    if j+1>=a-1 or diff!=[0]*j+[-1,1]+[0]*(a-3-j):raise ValueError('edge')
            old=x
    if wanted:raise ValueError('missing')
    print(a,len(data),size)
if __name__=='__main__':
    for a in map(int,sys.argv[1:]):audit(a,json.loads(Path(f'empty{a}.json').read_text()))
