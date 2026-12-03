"""Optimize the two endpoint splittings of a flagged subset chamber."""
from functools import lru_cache
from math import comb,gcd
from pathlib import Path
import json,sys
from count import types,load

def solver(p,cols):
    @lru_cache(None)
    def leaf(r):
        universe=set(range(p));variants=[]
        for dual in (False,True):
            for flip in (False,True):
                family=[]
                for path in cols[p-r if dual else r]:
                    end=path[0] if dual!=flip else path[-1]
                    u=universe.difference(end) if dual else end
                    family.append(tuple(sorted(p-1-i if flip else i for i in u)))
                variants.append(family)
        return variants
    @lru_cache(None)
    def dp(n,r,t,b):
        size=comb(n,r)
        if t<=max(0,r-(n-b)): return size//p
        if t>min(b,r):return 0
        if n==p:
            return max(sum(u[t-1]<b for u in family) for family in leaf(r))
        left=dp(n-1,r,t,b-1)+dp(n-1,r-1,t-1,b-1)
        right=dp(n-1,r,t,b)+dp(n-1,r-1,t,b)
        return max(left,right)
    return dp

def states(p,s):
    k=p-2
    for (h,d,t,b),mult in types_cached(k).items():
        n=p+h
        lo=max(0,s+k-p-p*d);hi=min(p-1,s+k-1-p*d)
        if hi<lo:continue
        if lo>0:
            if hi!=p-1:raise ValueError('two interior cuts')
            yield (n,k,k+1-t,n-lo-b),mult
        else:yield (n,k,t,hi+1+b),mult
types_cached=lru_cache(None)(types)

@lru_cache(None)
def chamber(n,k,t,b):
    return sum(comb(b,j)*comb(n-b,k-j) for j in range(max(t,k+b-n),min(k,b)+1))

def run(p):
    dp=solver(p,load(p));n=(p-1)**2; rows=[]
    for s in range(n+1):
        cnt=kept=unavoidable=0
        for args,m in states(p,s):
            size=chamber(*args)
            cnt+=m*size
            kept+=m*p*dp(*args)
            unavoidable+=m*(size%p)
        rows.append((cnt,kept,unavoidable))
    data=json.loads(Path(f'counts{p}.json').read_text())
    for c in data:
        l,h=c['lo'],c['hi']
        one=rows[l:h+1];rev=rows[n-h:n-l+1]
        if sum(v[0] for v in one)!=c['points']:raise ValueError('layer counts')
        best=max(sum(v[1] for v in f) for f in (one,rev))
        if best<c['kept']:raise ValueError('lost baseline')
        c['adaptive']=best
        c['chamber_loss_lower_bound']=min(sum(v[2] for v in f) for f in (one,rev))
    Path(f'peel{p}.json').write_text(json.dumps(data,indent=1))
    other=[c for c in data if not (c['hi']<p or n-c['lo']<p or c['lo']==c['hi'] and c['hi']%p in (2,p-1))]
    print(p,len(other),sum(c['adaptive'] for c in other),sum(c['points'] for c in other),
          min(c['adaptive']/c['points'] for c in other),sum(c['chamber_loss_lower_bound']>0 for c in other),flush=True)
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):run(p)
