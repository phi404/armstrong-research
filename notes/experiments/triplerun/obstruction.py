"""Exact cover count of the first failed minimum-gap shell. No SAT solver."""
from itertools import combinations
from functools import lru_cache
def test():
    n=7
    V=sorted(v for v in combinations(range(n),3) if min(v[1]-v[0],v[2]-v[1],n+v[0]-v[2])==1)
    masks=[]
    def grow(v,path,mask):
        if len(path)==n:
            masks.append(mask);return
        for j in range(3):
            w=v[:j]+(v[j]+1,)+v[j+1:]
            if w in V:grow(w,path+[w],mask|1<<V.index(w))
    for i,v in enumerate(V):grow(v,[v],1<<i)
    rows=[[m for m in masks if m>>i&1] for i in range(len(V))]
    @lru_cache(None)
    def count(left):
        if not left:return 1
        opts=min(([m for m in rows[i] if left&m==m] for i in range(len(V)) if left>>i&1),key=len)
        return sum(count(left^m) for m in opts)
    print('vertices,paths,partitions:',len(V),len(masks),count((1<<len(V))-1))
if __name__=='__main__':test()
