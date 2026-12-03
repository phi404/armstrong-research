"""Search only the factors of the outer cut. Save and independently check both."""
from itertools import combinations,product
from math import gcd
from pathlib import Path
import time,json,sys
from engine import solve
def tail(b,l,h):
    return [v for v in combinations(range(h-1),b-1) if l-2<=v[-1]<=h-2]
def get(name,k,vertices):
    f=Path('cert')/(name+'.json')
    if f.exists():return json.loads(f.read_text())
    if len(vertices)%k or len(vertices)>3000:return None
    try:
        if k==1:rows=[[v] for v in vertices]
        else:rows=solve(k,vertices,5)
    except RuntimeError as e:
        print(name,k,len(vertices),e,flush=True);return None
    f.write_text(json.dumps(rows,separators=(',',':')))
    return rows
def run(a):
    cuts=[c for c in range(1,a) if gcd(c,a)==1]
    manifest=[]
    for c,h in zip(cuts,cuts[1:]):
        l=c+1
        for b in range(2,h+1):
            Y=tail(b,l,h)
            for g in dict.fromkeys([gcd(a,b),b,a-b]):
                yname=f'Y{b}_{l}_{h}_{g}'
                if not get(yname,g,Y):continue
                xname=f'X{a}_{b}_{g}'
                vertices=[u+(j,) for u in combinations(range(a),b) for j in range(g)]
                if get(xname,a,vertices):
                    manifest.append([l,h,b,g,xname,yname]);break
            else:print('uncovered',a,l,h,b,flush=True)
        Path(f'manifest{a}.json').write_text(json.dumps(manifest))
    print(a,'factor certificates',len(manifest),flush=True)
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):run(n)
