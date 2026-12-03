"""Implicit certificate: recover an ascending ribbon from any target vertex."""
from bisect import bisect_left
from functools import lru_cache
from math import gcd
from audit import read

@lru_cache(None)
def index(file):
    return {tuple(v):(row,j) for row in read('cert/'+file+'.json') for j,v in enumerate(row)}
@lru_cache(None)
def manifest(a):
    return {(l,h,b):(X,Y) for l,h,b,g,X,Y in read(f'manifest{a}.json')}

def ribbon(x):
    a=len(x)+1;top=(a-1)**2;s=sum(x)
    if any(not 0<=v<a for v in x):raise ValueError('outside box')
    if 2*s>top:
        return [tuple(a-1-i for i in v) for v in reversed(ribbon(tuple(a-1-i for i in x)))]
    if s<=1:return [tuple(int(i==j) for i in range(a-1)) for j in range(-1,a-1)]
    ends=[i for i in range(1,a) if gcd(a,i)==1]
    if s>ends[-1]:raise ValueError('outside certificate')
    r=bisect_left(ends,s);l,h=ends[r-1]+1,ends[r]
    bars=[];v=-1
    for c in reversed(x[1:]):
        v+=1+c;bars.append(v)
    holes=tuple(sorted(a-1-i for i in set(range(a))-set(bars)))
    Y=tuple(i-a for i in bars if i>=a)+(s-2,)
    xf,yf=manifest(a)[l,h,len(holes)]
    tail,j=index(yf)[Y]
    head,_=index(xf)[holes+(j,)]
    path=[]
    for state in head:
        y=tail[state[-1]]
        b=sorted(set(range(a))-{a-1-i for i in state[:-1]})+[a+i for i in y[:-1]]
        marks=[-1]+b+[a+y[-1]]
        path.append(tuple(marks[i+1]-marks[i]-1 for i in range(len(marks)-2,-1,-1)))
    return path
