"""Uniform path constructors. Ranks of strict pairs start at 1."""
from itertools import combinations_with_replacement
from math import gcd


def triangle(n, order=None):
    length = n if n%2 else n-1
    count = n*(n-1)//(2*length)
    order = list(range(count)) if order is None else list(order)
    if sorted(order)!=list(range(count)):
        raise ValueError("invalid middle-level order")
    paths=[[] for _ in order]
    for t in range(1,2*n-2):
        left=max(0,t-n+1)
        active=[i for i in order if 2*i+1<=t<2*i+1+length]
        for offset,i in enumerate(active):
            u=left+offset
            paths[i].append((u,t-u))
    return paths


def insert(n,k):
    """Output (fixed weak tuple, chain of (weak tuple, marked index))."""
    for fixed in combinations_with_replacement(range(n-k+1),k-1):
        j=0
        path=[]
        for value in range(n-k+1):
            word=tuple(sorted((*fixed,value)))
            path.append((word,j))
            while j<k-1 and fixed[j]==value:
                j+=1
                path.append((word,j))
        yield fixed,path


def decode(a,s,weak):
    # Reflect the two holes; complement to recover the increasing bar residues.
    u,v=weak
    holes={a-1-u,a-2-v}
    bars=[-1]+[i for i in range(a) if i not in holes]+[s+a-2]
    return tuple(v-u-1 for u,v in reversed(list(zip(bars,bars[1:]))))


def empty(a):
    """Yield (interval, path) for the empty descent part, for a >= 3."""
    end=[s for s in range(1,(a-1)**2+1) if gcd(a,s)==1]
    yield (0,1),[tuple(int(i==j) for i in range(a-1)) for j in range(-1,a-1)]
    for lo,hi in zip((s+1 for s in end),end[1:]):
        if lo>=a:break
        if a%2:
            for s in range(lo,hi+1):
                for path in triangle(a):
                    yield (lo,hi),[decode(a,s,(u,v-1)) for u,v in path]
        else:
            for s in range(lo,hi+1,2):
                for _,path in insert(a,2):
                    yield (lo,hi),[decode(a,s+j,w) for w,j in path]
    for fixed,path in insert(a,2):
        if fixed!=(0,):
            yield (a,a+1),[decode(a,a+j,w) for w,j in path]
