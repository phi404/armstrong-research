from itertools import combinations
from pathlib import Path
import json, sys, time
from engine import solve
def slab(word):
    prefix=[0]*9
    verts=[]
    for j in range(len(word)+1):
        for ind in combinations(range(10),5):
            verts.append(tuple(p+sum(i>k for i in ind) for k,p in enumerate(prefix)))
        if j<len(word):prefix[word[j]]+=2
    return verts
if __name__=='__main__':
    for s in sys.argv[1:]:
        w=list(map(int,s))
        vs=slab(w)
        start=time.perf_counter()
        try:
            paths=solve(10,vs,10)
            idx={v:i for i,v in enumerate(vs)}
            Path(f'cert/S{s}.json').write_text(json.dumps([[idx[v] for v in row] for row in paths]))
            out=len(paths)
        except RuntimeError as e:out=str(e)
        print(s,out,time.perf_counter()-start,flush=True)
