"""Build the small list after deleting inactive/zero-sum blocks for g=6."""
from itertools import combinations,product,combinations_with_replacement
from math import prod
from pathlib import Path
from engine import solve
import json,time

def types():
    for m in range(6):
        for U in combinations_with_replacement((2,3,4),m):
            if any(sum(w)%6==0 for k in range(1,m+1) for w in combinations(U,k)):continue
            r=(-1-sum(U))%6
            if r==0:r=6
            if 2 in U and 3 in U or 3 in U and 4 in U:
                yield (2,3),0 # reflect a size-4 ordinary factor by reflection of complement
            else:yield U,r
def graph(U,r):
    lists=[list(combinations(range(6),k)) for k in U]
    if r:lists.append([v for v in combinations(range(6),r) if v[-1]>=4])
    return [sum(p,()) for p in product(*lists)]
if __name__=='__main__':
    for U,r in sorted(set(types())):
        vs=graph(U,r);t=time.monotonic()
        name='T'+''.join(map(str,U))+'_'+str(r)
        if len(vs)>6000:print(name,len(vs),'size cap',flush=True);continue
        try:rows=solve(6,vs,6)
        except RuntimeError as e:print(name,len(vs),str(e),flush=True);continue
        Path('cert',name+'.json').write_text(json.dumps(rows,separators=(',',':')))
        print(name,len(vs),len(rows),round(time.monotonic()-t,3),flush=True)
