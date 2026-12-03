from itertools import combinations,combinations_with_replacement,product
from math import comb,gcd
from pathlib import Path
import json

def read(f):return json.loads(Path(f).read_text())
def check(row,length):
    if len(row)!=length:raise ValueError("length")
    for u,v in zip(row,row[1:]):
        delta=[b-a for a,b in zip(u,v)]
        if min(delta)<0 or sum(delta)!=1:raise ValueError("edge")
def cert(name,expected,length):
    paths=read('cert/'+name+'.json')
    for row in paths:
        check(row,length)
        for v in row:expected.remove(tuple(v))
    if expected:raise ValueError("missing")
    return paths
def original(a,u,y):
    bars=sorted(set(range(a))-{a-1-v for v in u})+[a+i for i in y[:-1]]
    end=a+y[-1]
    return tuple(v-u-1 for u,v in reversed(list(zip([-1]+bars,bars+[end]))))
def audit(a):
    items=read(f'manifest{a}.json')
    ends=[1]+[i for i in range(2,a) if gcd(i,a)==1]
    intervals=[(u+1,v) for u,v in zip(ends,ends[1:])]
    by={};records=set()
    for l,h,b,g,X,Y in items:
        if (l,h) not in intervals or not 2<=b<=h or (l,h,b) in records:raise ValueError("record")
        records.add((l,h,b))
        xp=cert(X,{v+(j,) for v in combinations(range(a),b) for j in range(g)},a)
        yp=cert(Y,{v for s in range(l,h+1) for prefix in combinations(range(s-2),b-2)
                   for v in [prefix+(s-2,)]},g)
        by[l,h,b]=xp,yp
    cuts=[(0,1)]+[(l,h) for l,h in intervals if all((l,h,b) in records for b in range(2,h+1))]
    for l,h in cuts:
        want=set()
        for s in range(l,h+1):
            for u in combinations_with_replacement(range(a-1),s):
                x=[0]*(a-1)
                for i in u:x[i]+=1
                want.add(tuple(x))
        size=len(want)
        if l==0:rows=([tuple(int(i==j) for i in range(a-1)) for j in range(-1,a-1)],)
        else:
            rows=( [original(a,z[:-1],tail[z[-1]]) for z in head]
                for b in range(2,h+1) for head in by[l,h,b][0] for tail in by[l,h,b][1])
        nr=0
        for row in rows:
            check([tuple(sum(v[j:]) for j in range(a-1)) for v in row],a)
            for v in row:want.remove(v)
            nr+=1
        if want:raise ValueError("incomplete box slice")
        print(a,l,h,size,nr)
    return cuts
if __name__=='__main__':
    for a in (10,14):audit(a)
    for f in Path('.').glob('column*.json'):
        a=int(f.stem[6:]);vs=set(combinations(range(a),3))
        for row in read(f):
            check(row,a)
            for v in row:vs.remove(tuple(v))
        if vs:raise ValueError("missing triple")
    for f in Path('.').glob('paths*.json'):
        n,d=map(int,f.stem[5:].split('_'))
        vs={(x,y,z) for x,y,z in combinations(range(n),3) if min(y-x,z-y,n+x-z)==d}
        for row in read(f):
            check(row,n)
            for v in row:vs.remove(tuple(v))
        if vs:raise ValueError("missing shell")
