"""Independent Gaussian recurrence and common-normalizer routing audit."""
from math import gcd, lcm
from itertools import zip_longest
import json, time, platform


def gaussian_row(a, limit):
    # Rectangles of height k and width t. Split by the presence of a full column.
    prev=[[1] for _ in range(limit+1)]
    for k in range(1,a):
        row=[[1]]
        for t in range(1,limit+1):
            left=prev[t]
            right=[0]*k+row[t-1]
            row.append([u+v for u,v in zip_longest(left,right,fillvalue=0)])
        prev=row
    return prev


def normalized(poly,a,h):
    # Divide (1-q^h)G by 1-q^a, including the terminal zero tail.
    coeff=[]
    for i in range(len(poly)+h):
        v=poly[i] if i<len(poly) else 0
        if i>=h:v-=poly[i-h]
        if i>=a:v+=coeff[i-a]
        coeff.append(v)
    assert not any(coeff[-a:])
    return coeff[:-a]


def routes(a,h,t,m):
    for s in range(m,a+1):
        if s==h:continue
        eps=(s-a)%m==0 and (a%m!=0 or h%m!=0 or s>h)
        yield s+m*((t-int(eps))//m)


def main():
    clock=time.perf_counter()
    transitions=maps=changes=0
    for a in range(2,37):
        for h in range(1,a+1):
            last={}
            for t in range(1,81):
                if h%gcd(a,t):continue
                for m in range(1,a+1):
                    if m==h:continue
                    v=list(routes(a,h,t,m))
                    base=[j for j in range(m,a+1) if j!=h]
                    assert len(v)==len(set(v)) and min(v)>t and max(v)<t+a
                    assert all(y>=x and (y-x)%m==0 for x,y in zip(last.get(m,base),v))
                    last[m]=v
                    maps+=1
    for a in range(2,22):
        row=gaussian_row(a,55)
        for h in range(1,a+1):
            prev=None;g=0
            for t in range(1,56):
                if h%gcd(a,t):continue
                v=normalized(row[t],a,h)
                assert min(v)>=0
                if prev is not None:
                    assert all(x<=y for x,y in zip_longest(prev,v,fillvalue=0))
                    transitions+=1
                    changes+=g!=gcd(a,t)
                prev=v;g=gcd(a,t)
    print(json.dumps(dict(python=platform.python_version(),support_maps=maps,comparisons=transitions,
                     gcd_changes=changes,seconds=round(time.perf_counter()-clock,3))))
    for t in (2,4,6):
        print('a=8 h=4 t=',t, normalized(gaussian_row(8,t)[t],8,4))
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError("Run without -O so the coefficient checks are enabled.")
    main()
