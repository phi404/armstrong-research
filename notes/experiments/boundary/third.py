"""Recover the entire ribbon of any point in the new residue classes."""
import json,random
from count import load

def lookup(p):
    return {r:{v:path for path in paths for v in path} for r,paths in load(p).items()}

def ribbon(x,cols):
    p=len(x)+1;k=p-2;s=sum(x)
    if s%p==p-2 and s%p!=3:
        return [tuple(p-1-i for i in v) for v in reversed(ribbon(tuple(p-1-i for i in x),cols))]
    if s%p!=3:raise ValueError('endpoint')
    b=-1;bars=[]
    for gap in x[:0:-1]:
        b+=gap+1;bars.append(b)
    w=[b%p for b in bars];pi=sorted(range(k),key=lambda i:(w[i],-i))
    off=[0]
    for i,j in zip(pi,pi[1:]):off.append(off[-1]+int(i>j))
    y=[w[i]+h for i,h in zip(pi,off)]
    fixed=(pi[0]==k-1)
    zero=fixed and y[0]==0
    v=tuple(j-int(fixed) for j in y[int(zero):])
    first=tuple(j for j in v if j<p)
    ans=[]
    for z in cols[len(first)][first]:
        sub=([0] if zero else [])+[j+int(fixed) for j in z+v[len(first):]]
        bb=list(bars)
        for j,i in enumerate(pi):bb[i]=p*(bars[i]//p)+sub[j]-off[j]
        markers=[-1]+bb+[s+k]
        ans.append(tuple(v-u-1 for u,v in reversed(list(zip(markers,markers[1:])))))
    return ans
if __name__=='__main__':
    from itertools import product
    for p in (7,11,13):
        rng=random.Random(1618);cols=lookup(p);test=0;distinct=set();n=(p-1)**2
        sums=[s for s in range(n+1) if s%p in (3,p-2)]
        if p==7:points=(v for v in product(range(p),repeat=p-1) if sum(v) in sums)
        else:
            def draws():
                for s in sums:
                    for _ in range(24):
                        v=[0]*(p-1)
                        for i in range(s):v[rng.choice([j for j,c in enumerate(v) if c<p-1])]+=1
                        yield tuple(v)
            points=draws()
        for x in points:
            if p==7 and x in distinct:continue
            paths=ribbon(x,cols);test+=1
            if x not in paths or len(set(paths))!=p:raise ValueError('length')
            for i,y in enumerate(paths):
                if sum(y)!=sum(x) or not 0<=min(y)<=max(y)<p or ribbon(y,cols)!=paths:raise ValueError('point')
                if i:
                    changes=[(j,v-u) for j,(u,v) in enumerate(zip(paths[i-1],y)) if u!=v]
                    if len(changes)!=2 or changes!=[(changes[0][0],-1),(changes[0][0]+1,1)]:raise ValueError('edge')
                if p==7:
                    if y in distinct:raise ValueError('overlap')
                    distinct.add(y)
        print(json.dumps(dict(p=p,checked_paths=test,full_enumeration=p==7,distinct_points_if_full=len(distinct) if p==7 else None)))
