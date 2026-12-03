"""End-to-end tests in the original coordinates. Full first new a=10 slice and all other cuts sampled."""
from decoder import ribbon,cuts
from functools import cache
from random import Random
from math import comb
import json,time
def check(x,l,h):
    row=ribbon(x);a=len(x)+1
    assert len(row)==a and x in row and len(set(row))==a
    for u in row:assert all(v in range(a) for v in u) and l<=sum(u)<=h
    for u,v in zip(row,row[1:]):
        diff=[sum(v[i:])-sum(u[i:]) for i in range(a-1)]
        assert sorted(diff)==[0]*(a-2)+[1]
    return row
@cache
def counts(a,n,s):
    if n==0:return int(s==0)
    return sum(counts(a,n-1,s-i) for i in range(max(0,s-(a-1)*(n-1)),min(s,a-1)+1))
def uniform(a,s,rng):
    result=[]
    for n in range(a-1,0,-1):
        roll=rng.randrange(counts(a,n,s))
        for i in range(min(a-1,s)+1):
            v=counts(a,n-1,s-i)
            if roll<v:break
            roll-=v
        result.append(i);s-=i
    return tuple(result)
def all_points(a,n,s,prefix=()):
    if n==0:
        if s==0:yield prefix
        return
    for i in range(max(0,s-(a-1)*(n-1)), min(s,a-1)+1):
        yield from all_points(a,n-1,s-i,prefix+(i,))
def run():
    if not __debug__:
        raise RuntimeError("Run original.py without -O so its checks are enabled.")
    rng=Random(20261201)
    for a in (10,12):
        start=time.monotonic();samples=0
        for l,h in cuts(a):
            for s in range(l,h+1):
                for _ in range(20):
                    x=uniform(a,s,rng);row=check(x,l,h)
                    assert all(ribbon(u)==row for u in row)
                    samples+=1
        print('sampled',a,samples,round(time.monotonic()-start,3),flush=True)
    a=10;l=12;h=13;seen=set();n=0;start=time.monotonic()
    for s in range(l,h+1):
        for x in all_points(a,a-1,s):
            n+=1
            if x not in seen:
                row=check(x,l,h)
                for u in row:
                    assert u not in seen
                    seen.add(u)
    assert len(seen)==n==sum(counts(a,a-1,s) for s in range(l,h+1))
    print('full original slice',a,l,h,n,n//a,round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':run()
