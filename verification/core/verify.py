"""Independent exhaustive verifier of the finite hypotheses. Uses standard library only."""
from itertools import product,combinations
from collections import Counter
from functools import cache
from pathlib import Path
from math import gcd,comb
import json,sys
D=Path(__file__).resolve().parent/'cert'
def read(f):return json.loads((D/f).read_text())
def need(ok,msg):
    if not ok:raise ValueError(msg)
def directions(row):
    out=[]
    for u,v in zip(row,row[1:]):
        d=tuple(b-a for a,b in zip(u,v))
        plus=d.index(1)
        need(d==tuple(int(i==plus)-int(i==plus-1) for i in range(len(d))),('bad projected edge',u,v))
        out.append(plus)
    return tuple(out)
def edge(u,v):
    d=[b-a for a,b in zip(u,v)]
    i=d.index(-1)
    need(i+1<len(d) and d[i+1]==1 and d.count(0)==len(d)-2,('invalid physical move',u,v))
def cuts(a):
    lo=0
    for hi in range(1,(a-1)**2+1):
        if gcd(a,hi)==1:
            yield lo,hi
            lo=hi+1
@cache
def base(g):
    parts=read(f'a{g}.json')['slices'];unseen=set(product(range(g),repeat=g-1));lookup={}
    need([(x['lo'],x['hi']) for x in parts]==list(cuts(g)),'base cuts')
    for part in parts:
        for path in part['ribbons']:
            need(len(path)==g,'small length')
            w=directions(path)
            for u in path:
                need(len(u)==g-1 and all(type(v) is int for v in u),"invalid base coordinates")
                t=tuple(u);unseen.remove(t)
                need(part['lo']<=sum(t)<=part['hi'],'base crosses cut')
                lookup[t]=(tuple(map(tuple,path)),w)
    need(not unseen,'base coverage')
    return lookup
def check_columns(a,k):
    if k==1:rows=[[(i,) for i in range(a)]]
    elif (D/f'col{a}_{k}.json').exists():rows=read(f'col{a}_{k}.json')
    else:rows=[[tuple(p[:-1]) for p in row] for row in read(f'X{a}_{k}.json')]
    seen=set(combinations(range(a),k))
    for row in rows:
        need(len(row)==a,'column length')
        for u in row:
            need(len(u)==k and all(type(v) is int for v in u),"invalid column coordinates")
            seen.remove(tuple(u))
        for u,v in zip(row,row[1:]):
            need(sum(v)-sum(u)==1 and all(i<=j for i,j in zip(u,v)),'column move')
    need(not seen,'column coverage')
@cache
def bridge(a,k,w):
    # Check every orientation in the physical coordinate system, even when a file is reused.
    candidates=[]
    for refl in range(2):
        for neg in range(2):
            z=tuple(a-2-i if refl else i for i in w)
            flip=refl^neg
            candidates.append((a-k if neg else k,z[::-1] if flip else z,refl,neg))
    m,word,refl,neg=min(candidates)
    label='bridge_%d_%d_'%(a,m)+'-'.join(map(str,word))+'.json'
    mask=list(combinations(range(a),m))
    shifts=[[0]*a]
    for i in w:
        v=shifts[-1].copy();v[i]-=2;v[i+1]+=2;shifts.append(v)
    g=len(shifts)
    unseen=set(range(g*len(mask)))
    for row in read(label):
        need(len(row)==a,'slab length')
        prev=None
        for ident in (reversed(row) if refl^neg else row):
            need(type(ident) is int, "nonintegral vertex index")
            unseen.remove(ident)
            j,r=divmod(ident,len(mask))
            sh=shifts[g-1-j if refl^neg else j]
            bits=[int(((a-1-i if refl else i) in mask[r])!=bool(neg)) for i in range(a)]
            need(sum(bits)==k,'slab weight')
            x=[b+t for b,t in zip(bits,sh)]
            if prev is not None:edge(prev,x)
            prev=x
    need(not unseen,'slab coverage')
    return label
@cache
def local(a,g,c,offset):
    # Enumerate the active coarse group for all quotient patterns and sums.
    counts=Counter();types=set()
    p=next(d for d in range(2,g+1) if g%d==0)
    for v in product(range(c),*[range(a//2)]*(g-1)):
        T=sum(v)
        if T%p==0 or (T-c)%p==0:continue
        d=tuple(x%g for x in v)
        path,w=base(g)[d[1:]]
        for u in path:
            augmented=(sum(d)-sum(u),)+u
            actual=[x-y+z for x,y,z in zip(v,d,augmented)]
            need(0<=actual[0]<c and all(0<=x<a//2 for x in actual[1:]),'cap')
            need(tuple(x//g for x in actual)==tuple(x//g for x in v),'coarse cell')
        counts[T]+=1
        types.add(tuple(i+offset for i in w))
    return counts,types
def conv(arr,poly):
    ans=[0]*(len(arr)+len(poly)-1)
    for i,x in enumerate(arr):
        for j,y in enumerate(poly):ans[i+j]+=x*y
    return ans
def ways(caps):
    counts=[1]
    for cap in caps:counts=conv(counts,[1]*cap)
    return counts
def coef(seq,i):return seq[i] if 0<=i<len(seq) else 0
def run(a):
    exceptional=sorted({gcd(a,k) for k in range(1,a,2)}-{1})
    columns=[k for k in range(1,a//2+1,2) if gcd(a,k)==1]
    for k in columns:check_columns(a,k)
    outer=ways([a]*(a-1));total=0;labels=set();census=[];bridge_points=0
    for l,h in cuts(a):
        w=(h-l+1)//2
        need(h-l+1==2*w,'width')
        coeff=ways([w]+[a//2]*(a-1))
        points=exception_points=0
        for k in range(1,a,2):
            M=(h-k)//2
            coarse_count=coef(coeff,M);g=gcd(a,k)
            if not coarse_count:continue
            if g>1:
                certified=0
                for off in range(0,a,g):
                    c=w if off==0 else a//2
                    active,words=local(a,g,c,off)
                    for word in words:labels.add(bridge(a,k,word))
                    outside=[1]
                    for j in range(0,a,g):
                        if j==off:continue
                        sizes=ways([w if j==0 else a//2]+[a//2]*(g-1))
                        if j!=0 and (off==0 or j<off):
                            p=next(d for d in range(2,g+1) if g%d==0)
                            sizes=[x if t%p==0 else 0 for t,x in enumerate(sizes)]
                        outside=conv(outside,sizes)
                    certified+=sum(n*coef(outside,M-t) for t,n in active.items())
                need(certified==coarse_count,('coarse census',a,l,h,k,certified,coarse_count))
                exception_points+=certified*comb(a,k)
            points+=coarse_count*comb(a,k)
        need(points==sum(outer[l:h+1]) and points%a==0,'slice census')
        total+=points;bridge_points+=exception_points
        census.append(dict(lo=l,hi=h,points=points,ribbons=points//a,bridge_points=exception_points))
    need(total==a**(a-1),'box census')
    print(json.dumps(dict(a=a,cuts=len(census),points=total,ribbons=total//a,columns=columns,bridges=len(labels),exception_points=bridge_points,checked_orientations=bridge.cache_info().currsize,slices=census)))
if __name__=='__main__':
    for s in sys.argv[1:]:
        bridge.cache_clear()
        run(int(s))
