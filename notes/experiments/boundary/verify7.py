"""Independent direct expansion on the seven-letter box. No subset-DP imports."""
from itertools import permutations, combinations, product
from collections import Counter
from pathlib import Path
from math import gcd
import json

def subsets_family(a):
    family={}
    for r in range(1,a):
        src=json.loads((Path('columns')/str(a)/f'{r}.json').read_text())
        raw=[[tuple(reversed(q)) for q in row] for row in src['paths']]
        family[r]=raw
    return family

def fill(a,n,r,t,b,family):
    if not 0<=r<=n:return []
    if n==a:
        best=[]
        for dual,rev in product((False,True),repeat=2):
            accepted=[]
            for row in family[a-r if dual else r]:
                vals=[]
                for u in row:
                    S=set(range(a))-set(u) if dual else set(u)
                    vals.append(tuple(sorted(a-1-x if rev else x for x in S)))
                if rev!=dual:vals.reverse()
                if all(sum(x<b for x in y)>=t for y in vals):accepted.append(vals)
            if len(accepted)>len(best):best=accepted
        return best
    options=[]
    for left in (True,False):
        rows=[]
        for occupied in (False,True):
            threshold=b-int(left)
            rem=t-int(occupied and (0 if left else n-1)<b)
            for row in fill(a,n-1,r-int(occupied),rem,threshold,family):
                translated=[]
                for u in row:
                    v=tuple(x+int(left) for x in u)
                    if occupied:v=((0,)+v) if left else (v+(n-1,))
                    translated.append(v)
                rows.append(translated)
        options.append(rows)
    return max(options,key=len)

def main():
    p=7;k=p-2;family=subsets_family(p);seen=set();hist=Counter()
    from functools import lru_cache
    cached=lru_cache(None)(lambda n,r,t,b:fill(p,n,r,t,b,family))
    for pi in permutations(range(k)):
        d=sum(pi.index(i)>pi.index(i+1) for i in range(k-1))
        off=[0]
        for i,j in zip(pi,pi[1:]):off.append(off[-1]+int(i>j))
        n=p+off[-1];t=pi.index(k-1)+1
        for s in range((p-1)**2+1):
            lo=max(0,s+k-p-p*d);hi=min(p-1,s+k-1-p*d)
            if lo>hi:continue
            rows=cached(n,k,k+1-t,n-lo-off[t-1]) if lo else cached(n,k,t,hi+1+off[t-1])
            for row in rows:
                prev=None
                for sub in (reversed(row) if lo else row):
                    y=tuple(n-1-x for x in reversed(sub)) if lo else sub
                    w=[0]*k
                    for i,j in enumerate(pi):w[j]=y[i]-off[i]
                    bars=[w[0]]
                    for u,v in zip(w,w[1:]):bars.append((bars[-1]//p+int(u>=v))*p+v)
                    markers=[-1]+bars+[s+k]
                    x=tuple(v-u-1 for u,v in reversed(list(zip(markers,markers[1:]))))
                    if sum(x)!=s or min(x)<0 or max(x)>=p or x in seen:raise ValueError(('vertex',x))
                    if prev:
                        diff=tuple(v-u for v,u in zip(prev,x))
                        # prev-x has +1 immediately before -1.
                        if not any(diff==tuple(int(i==j)-int(i==j+1) for i in range(p-1)) for j in range(p-2)):
                            raise ValueError(('edge',prev,x))
                    prev=x;seen.add(x);hist[s]+=1
    cuts=json.loads(Path('peel7.json').read_text());maxs=(p-1)**2
    for cut in cuts:
        l,h=cut['lo'],cut['hi']
        if cut['adaptive']!=max(sum(hist[s] for s in range(l,h+1)),sum(hist[maxs-s] for s in range(l,h+1))):
            raise ValueError('count mismatch')
    print(json.dumps(dict(p=p,enumerated_forward_points=len(seen),verified_cuts=len(cuts))))
if __name__=='__main__':main()
