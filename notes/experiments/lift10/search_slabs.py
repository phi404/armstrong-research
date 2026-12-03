"""Search finite bridge templates. Workers do not share a Z3 context."""
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path
from math import gcd
import json,time,sys
from engine import solve
BASE=Path(__file__).resolve().parent/'cert'
def coarse_words(g):
    rows=json.loads((BASE/f'a{g}.json').read_text())['slices']
    words=set()
    for part in rows:
        for path in part['ribbons']:
            w=tuple(next(i for i,(a,b) in enumerate(zip(u,v)) if b>a) for u,v in zip(path,path[1:]))
            words.add(w)
    return words
def form(a,k,w):
    # Reflection and complementation separately reverse the path direction.
    # Complementation exchanges k with a-k, reflection does not.
    vals=[]
    for mir in (False,True):
        for comp in (False,True):
            q=tuple(a-2-i if mir else i for i in w)
            if mir!=comp:q=q[::-1]
            vals.append((a,a-k if comp else k,q))
    return min(vals)
def jobs(a):
    for k in range(1,a,2):
        g=gcd(a,k)
        if g>1:
            for offset in range(0,a,g):
                for w in coarse_words(g):
                    yield form(a,k,tuple(offset+i for i in w))
def fname(a,k,w):
    return BASE/('bridge_%d_%d_'%(a,k)+'-'.join(map(str,w))+'.json')
def task(args):
    (a,k,w),seconds=args
    out=fname(a,k,w)
    if out.exists():return
    subsets=list(combinations(range(a),k))
    layer0=[tuple(sum(i>t for i in b) for t in range(a-1)) for b in subsets]
    shift=[0]*(a-1)
    vs=[]
    for j in range(len(w)+1):
        vs.extend(tuple(x+y for x,y in zip(v,shift)) for v in layer0)
        if j<len(w):shift[w[j]]+=2
    start=time.monotonic()
    try:
        paths=solve(a,vs,seconds)
        idx={v:i for i,v in enumerate(vs)}
        out.write_text(json.dumps([[idx[v] for v in path] for path in paths],separators=(',',':')))
        status=len(paths)
    except RuntimeError as exc:status=str(exc)
    return a,k,w,status,round(time.monotonic()-start,2)
if __name__=='__main__':
    tasks=sorted({x for a in map(int,sys.argv[3:]) for x in jobs(a)})
    print('templates',len(tasks),flush=True)
    with ProcessPoolExecutor(int(sys.argv[1])) as pool:
        for result in pool.map(task,[(x,int(sys.argv[2])) for x in tasks]):
            if result: print(*result,flush=True)
