"""Independent checker for a compressed certificate. --expand marks every global point."""
from collections import Counter
from itertools import accumulate, product
from math import gcd
import argparse, json
from pathlib import Path

def need(x,problem):
    if not x:raise ValueError(problem)

def sector_map(a,maximum):
    upper=[k for k in range(1,maximum+1) if gcd(k,a)==1]
    lookup={}
    lower=0
    for k in upper:
        for s in range(lower,k+1):lookup[s]=(lower,k)
        lower=k+1
    need(lower==maximum+1,'last cut')
    return lookup

def check(path,a,b,expand=False,bits=False):
    doc=json.loads(path.read_text())
    d=a-1
    if bits:
        need(a==8 and b==2 and set(doc)=={'1','3','5','7'},'odd weights')
        sectors=[]
        for k,rows in doc.items():
            k=int(k)
            ribbons=[]
            for row in rows:
                need(all(type(m) is int and 0<=m<(1<<a) and m.bit_count()==k
                         for m in row),'word weight')
                ribbons.append([[(m>>j)&1 for j in range(1,a)] for m in row])
            sectors.append(dict(lo=k-1,hi=k,ribbons=ribbons))
    else:
        need(doc['a']==a and doc['b']==b,'parameters')
        sectors=doc['slices']
    local=sector_map(a,d*(b-1))
    global_map=sector_map(a,d*d)
    expected=set(product(range(b),repeat=d))
    seen=set()
    sectors_seen=set()
    span=Counter()
    for sector in sectors:
        lh=sector['lo'],sector['hi']
        need(lh not in sectors_seen,'duplicate slice')
        sectors_seen.add(lh)
        for row in sector['ribbons']:
            need(len(row)==a,'length')
            used=[]
            prev=None
            for p in row:
                x=tuple(p)
                need(all(type(t) is int for t in x) and x in expected
                     and x not in seen,'invalid or duplicate point')
                seen.add(x)
                need(local[sum(x)]==lh,'local cut')
                y=list(accumulate(reversed(x)))
                if prev is not None:
                    delta=[v-u for u,v in zip(prev,y)]
                    need(sum(delta)==1 and min(delta)>=0,'not a tilted cover')
                    used.append(delta.index(1))
                prev=y
            if bits:need(len(set(used))==d,'repeated direction')
            span[min(map(sum,row)),max(map(sum,row))]+=1
    need(seen==expected and sectors_seen==set(local.values()),'local coverage')
    need(a%b==0,'incompatible width')
    shifts=list(product(range(a//b),repeat=d))
    sums=Counter(sum(z)*b for z in shifts)
    counts=Counter()
    for shift,freq in sums.items():
        for (l,h),mult in span.items():
            g=global_map[shift+l]
            need(g==global_map[shift+h],'crossed translated cut')
            counts[g]+=freq*mult
    need(set(counts)==set(global_map.values()) and a*sum(counts.values())==a**d,'global sectors')
    if expand:
        def index(x):
            v=0
            for digit in x:v=a*v+digit
            return v
        codes=[index(x) for x in seen]
        marked=bytearray(a**d)
        for z in shifts:
            base=b*index(z)
            for c in codes:
                need(not marked[base+c],'duplicate in expanded box')
                marked[base+c]=1
        need(marked.count(1)==a**d,'expanded coverage')
    print(f'PASS a={a}, {len(seen)} local points, {len(shifts)} translates, '
          f'{len(counts)} global sectors, {a**d} points, {sum(counts.values())} ribbons; '
          f'expanded={expand}, all directions={bits}')
    return counts

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file',type=Path)
    p.add_argument('a',type=int)
    p.add_argument('b',type=int)
    p.add_argument('--bits',action='store_true')
    p.add_argument('--expand',action='store_true')
    o=p.parse_args()
    check(o.file,o.a,o.b,o.expand,o.bits)
