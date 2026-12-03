"""Tight cyclic-gap shells are cycles, cut only at actual linear wrap edges."""
from itertools import combinations
from math import gcd
def test(n):
    d=n//3;k=n-3*d
    S={(x,y,z) for x,y,z in combinations(range(n),3) if min(y-x,z-y,n+x-z)==d}
    # All edges that stay on the shell (one chooses the specific free-particle rule).
    succ={};wrap=[]
    for v in S:
        gaps=[(v[(i+1)%3]-v[i])%n for i in range(3)]
        i=next(i for i in range(3) if gaps[i]>d and gaps[(i+1)%3]==d)
        if v[i]!=n-1:succ[v]=tuple(sorted(v[:i]+(v[i]+1,)+v[i+1:]))
        else:wrap.append(v)
    lengths=[]
    for v in S-set(succ.values()):
        L=1
        while v in succ:L+=1;v=succ[v]
        lengths.append(L)
    return k,sorted(lengths)
if __name__=='__main__':
    for n in range(4,61):
        if gcd(n,3)==1:print(n,test(n))
