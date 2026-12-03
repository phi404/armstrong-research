"""Construct the strip decomposition in strict subset coordinates."""
from ribbons import insert,triangle

def family(n,k,width):
    if not 1<=k<n or width<1:
        raise ValueError("require 1 <= k < n and positive width")
    if n%2 and min(k,n-k)==2:
        for level in range(width):
            for path in triangle(n):
                if k!=2:
                    path=[tuple(sorted(set(range(n))-set(v))) for v in reversed(path)]
                yield [(v,level) for v in path]
        return
    blocks=None
    for b in range(width//(n-k)+1):
        left=width-b*(n-k)
        if not left%k:
            blocks=[False]*(left//k)+[True]*b
            break
    if blocks is None:raise ValueError("width outside the insertion construction")
    base=0
    for dual in blocks:
        r=n-k if dual else k
        for _,path in insert(n,r):
            result=[]
            for w,h in path:
                subset={x+i for i,x in enumerate(w)}
                if dual:
                    subset=set(range(n))-subset
                    h=r-1-h
                result.append((tuple(sorted(subset)),base+h))
            yield list(reversed(result)) if dual else result
        base+=r
