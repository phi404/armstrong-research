"""Count ribbons surviving a terminal flag without enumerating all p^k words."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb,gcd
from pathlib import Path
import json,sys


def load(p):
    rows={}
    for r in range(1,p):
        f=Path('columns')/str(p)/f'{r}.json'
        doc=json.loads(f.read_text())
        paths=[tuple(tuple(reversed(v)) for v in path) for path in doc['paths']]
        seen=set()
        for path in paths:
            if len(path)!=p:raise ValueError('length')
            for j,v in enumerate(path):
                if v in seen:raise ValueError('overlap')
                seen.add(v)
                if j and sorted(b-a for a,b in zip(path[j-1],v))!=[0]*(r-1)+[1]:
                    raise ValueError('edge')
        if seen!=set(combinations(range(p),r)):raise ValueError('missing subset')
        rows[r]=paths
    return rows


def types(k):
    # pi lists indices by (letter, -position). D counts adjacent original indices
    # ordered from right to left. Record slot and strictifying offset of last letter.
    layer={(0,-1,0,0,0,0):1}
    for length in range(k):
        following=defaultdict(int)
        for (mask,last,h,d,t,b),n in layer.items():
            for i in range(k):
                if mask>>i&1:continue
                nh=h+(last>i)
                nd=d+(i<k-1 and bool(mask>>(i+1)&1))
                state=(mask|1<<i,i,nh,nd,length+1 if i==k-1 else t,
                       nh if i==k-1 else b)
                following[state]+=n
        layer=following
    out=Counter()
    for (_,_,h,d,t,b),n in layer.items():out[h,d,t,b]+=n
    return out


def exact(p,cols):
    k=p-2;starts=Counter();population=Counter()
    @lru_cache(None)
    def endpoints(h,t,b):
        freq=Counter()
        for r in range(max(1,k-h),k+1):
            tailcount=k-r
            if t<=r:
                for path in cols[r]:
                    freq[path[0][t-1]-b,path[-1][t-1]-b]+=comb(h,tailcount)
            else:
                j=t-r
                for z in range(j-1,h-tailcount+j):
                    mult=comb(z,j-1)*comb(h-1-z,tailcount-j)
                    val=p+z-b
                    freq[val,val]+=mult*len(cols[r])
        return freq
    typ=types(k)
    for (h,d,t,b),mult in typ.items():
        for (u,v),count in endpoints(h,t,b).items():
            # last bar = p*d+letter, final gap = s+k-1-last bar
            for s in range(p*d+v-k+1,p*d+u-k+1+p):
                starts[s]+=mult*count
    pop=[1]
    for _ in range(p-1):
        pop=[sum(pop[max(0,s-p+1):s+1]) for s in range(len(pop)+p-1)]
    total=(p-1)**2;cuts=[];previous=-1
    for c in range(1,total+1):
        if gcd(c,p)!=1:continue
        lo=previous+1
        n=sum(pop[lo:c+1]); f=sum(starts[s] for s in range(lo,c+1))
        rev=sum(starts[total-s] for s in range(lo,c+1))
        cuts.append(dict(lo=lo,hi=c,points=n,forward=f,reverse=rev,kept=p*max(f,rev)))
        previous=c
    return cuts
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        cuts=exact(p,load(p))
        Path(f'counts{p}.json').write_text(json.dumps(cuts,indent=1))
        print(p,sum(c['kept'] for c in cuts),sum(c['points'] for c in cuts),flush=True)
