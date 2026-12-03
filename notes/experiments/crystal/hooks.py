"""Eight-point paths for columns of heights 1 and 7; witness-independent cover checks."""
import json
from pathlib import Path
from itertools import combinations

def patterns():
    result={}
    for key,group in json.loads(Path('binary8.json').read_text()).items():
        for row in group:
            diffs=[]
            for u,v in zip(row,row[1:]):
                options=[i for i in range(7) if u&(1<<i) and not u&(2<<i) and v==u+(1<<i)]
                if len(options)!=1:raise ValueError('binary edge')
                diffs+=options
            if sorted(diffs)!=list(range(7)):raise ValueError('colors')
            for u in row:
                if u in result or u.bit_count()!=int(key):raise ValueError('binary coverage')
                result[u]=row
    if set(result)!={u for u in range(256) if u.bit_count()%2}:raise ValueError('odd sector')
    return result

def comp_path(x,table):
    mask=sum((v%2)<<i for i,v in enumerate(x))
    return [tuple(v-v%2+((w>>i)&1) for i,v in enumerate(x)) for w in table[mask]]

def path(x,y,table):
    odd=sum(x)%2
    if (odd and y[0]==0) or (not odd and x[0]>0):
        save=1-odd
        return [((v[0]+save,)+v[1:],y) for v in comp_path((x[0]-save,)+x[1:],table)]
    save=odd
    return [(x,(v[-1]+save,)+v[-2::-1]) for v in comp_path(((y[0]-save,)+y[1:])[::-1],table)]

def compositions(total,d=8):
    if d==1:yield (total,);return
    for v in range(total+1):
        for t in compositions(total-v,d-1):yield (v,)+t

def entries(x,y):
    cols=[tuple(i for i in range(8) if i!=j) for j in reversed(range(8)) for _ in range(y[j])]
    cols += [(j,) for j in range(8) for _ in range(x[j])]
    rows=[tuple(c[i] for c in cols if len(c)>i) for i in range(7)]
    if any(tuple(sorted(r))!=r for r in rows):raise ValueError('row')
    return sum(rows,())

def check(p,q,tab):
    universe={(x,y) for x in compositions(p) for y in compositions(q) if not x[0]*y[0]}
    seen=set()
    for u in universe:
        if u in seen:continue
        seq=path(*u,tab);colors=[]
        for i,v in enumerate(seq):
            if v not in universe or v in seen or path(*v,tab)!=seq:raise ValueError('partition')
            seen.add(v);current=entries(*v)
            if i:
                dif=[(s,t) for s,t in zip(previous,current) if s!=t]
                if len(dif)!=1 or dif[0][1]!=dif[0][0]+1:raise ValueError('move')
                colors.append(dif[0][0])
            previous=current
        if sorted(colors)!=list(range(7)):raise ValueError('color list')
    if seen!=universe:raise ValueError('coverage')
    return dict(p=p,q=q,tableaux=len(seen),chains=len(seen)//8)
if __name__=='__main__':
    table=patterns()
    for p,q in [(1,0),(0,3),(5,0),(2,1),(1,2),(3,2),(2,3),(9,0)]:
        print(json.dumps(check(p,q,table)),flush=True)
