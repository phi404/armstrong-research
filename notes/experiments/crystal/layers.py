"""Implicit certificates in the original orientation (coordinates have weights 1,...,a-1)."""
from itertools import product
from collections import Counter
from pathlib import Path
import json,sys
from transfer import load_columns,path_through

def supported(a):
    n=(a-1)**2
    base={1,*range(2,a)}
    base.update(s for s in range(2,n+1) if s%a==2)
    # Return actual closed intervals; the reflection of [0,1] has two layers.
    spans={(0,1)}|{(s,s) for s in base if s!=1}
    return sorted(spans|{(n-hi,n-lo) for lo,hi in spans})

def lifted(x,cols):
    a=len(x)+1; n=(a-1)**2;s=sum(x)
    if s in (0,1):
        return [(0,)*(a-1)]+[tuple(int(i==j) for i in range(a-1)) for j in range(a-1)]
    if 2<=s<a:
        # Occupied positions are a weakly increasing list. Strictify by adding 0,1,...
        occupied=[j for j,v in enumerate(x) for _ in range(v)]
        subset=tuple(j+b for b,j in enumerate(occupied))
        first=tuple(j for j in subset if j<a);tail=subset[len(first):]
        out=[]
        for y in cols[len(first)][first]:
            bins=[0]*(a-1)
            for i,j in enumerate(y+tail):bins[j-i]+=1
            out.append(tuple(bins))
        return out
    if s%a==2:
        gaps=x[::-1];pos=-1;bars=[]
        for gap in gaps[:-1]:
            pos+=1+gap;bars.append(pos)
        blocks=[b//a for b in bars]
        out=[]
        for w in path_through(tuple(b%a for b in bars),a,cols):
            b=[-1]+[a*j+v for j,v in zip(blocks,w)]+[s+a-2]
            out.append(tuple((v-u-1) for u,v in reversed(list(zip(b,b[1:])))))
        return out
    if n-s<=a-1 or (n-s)%a==2:
        return [tuple(a-1-j for j in y) for y in reversed(lifted(tuple(a-1-j for j in x),cols))]
    raise ValueError('outside the claimed slices')

def check(a,cols):
    spans=supported(a);info={}
    for lo,hi in spans:
        cnt=Counter()
        # DP for full layer size.
        counts=[1]
        for _ in range(a-1):
            counts=[sum(counts[max(0,j-a+1):j+1]) for j in range(len(counts)+a-1)]
        wanted=sum(counts[lo:hi+1])
        if wanted%a:raise ValueError('size')
        info[str((lo,hi))]=wanted
    return info

if __name__=='__main__':
    import random
    for a in (7,11,13):
        cols=load_columns(a,'cert' if a==7 else f'col{a}')
        info=check(a,cols);rng=random.Random(20261130);seen=set()
        spans=supported(a)
        steps={tuple(int(i==j)-int(i==j-1) for i in range(a-1)) for j in range(a-1)}
        if a==7:
            valid={s for lo,hi in spans for s in range(lo,hi+1)}
            samples=(x for x in product(range(a),repeat=a-1) if sum(x) in valid)
        else:
            def draw():
                for lo,hi in spans:
                    for _ in range(12):
                        x=[0]*(a-1)
                        for j in range(rng.randint(lo,hi)):
                            i=rng.choice([i for i,v in enumerate(x) if v<a-1]);x[i]+=1
                        yield tuple(x)
            samples=draw()
        checked=0
        for x in samples:
            if a==7 and x in seen:continue
            p=lifted(x,cols);checked+=1
            lo,hi=next(b for b in spans if b[0]<=sum(x)<=b[1])
            if len(p)!=a or x not in p or len(set(p))!=a:raise ValueError(('path',x))
            for i,y in enumerate(p):
                if not (lo<=sum(y)<=hi and all(0<=v<a for v in y)):raise ValueError('bounds')
                if i and tuple(v-u for u,v in zip(p[i-1],y)) not in steps:raise ValueError('edge')
                if lifted(y,cols)!=p:raise ValueError('inconsistent')
                if a==7:
                    if y in seen:raise ValueError('overlap')
                    seen.add(y)
        if a==7 and len(seen)!=sum(info.values()):raise ValueError('missing')
        print(json.dumps(dict(a=a,intervals=len(spans),total_intervals=(a-2)*(a-1)+1,
            points=sum(info.values()),checked_paths=checked,complete_enumeration=a==7,slice_sizes=info)),flush=True)
