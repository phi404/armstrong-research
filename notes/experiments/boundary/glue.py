"""Direct test of the weak-descent-preserving refinement, with bounded exact cover."""
from bisect import bisect_left
from collections import defaultdict
from itertools import product
from math import gcd
import json,sys
from pathlib import Path

def groups(a):
    ends=[s for s in range(1,(a-1)**2+1) if gcd(s,a)==1]
    out=defaultdict(list)
    for x in product(range(a),repeat=a-1):
        b=-1;word=[]
        for v in x[:0:-1]:
            b+=1+v;word.append(b%a)
        d=''.join('1' if u>=v else '0' for u,v in zip(word,word[1:]))
        out[ends[bisect_left(ends,sum(x))],d].append(x)
    return out

def solve(a,group,nodelimit):
    lookup={x:i for i,x in enumerate(group)};adj=[]
    for x in group:
        succ=[]
        for j in range(a-1):
            y=list(x);y[j]+=1
            if j:y[j-1]-=1
            if tuple(y) in lookup:succ.append(lookup[tuple(y)])
        adj.append(succ)
    candidates=[];containing=[[] for _ in group]
    def extend(path):
        if len(path)==a:
            num=len(candidates);mask=sum(1<<i for i in path)
            candidates.append((mask,path))
            for i in path:containing[i].append(num)
        else:
            for j in adj[path[-1]]:extend(path+(j,))
    for i in range(len(group)):extend((i,))
    nodes=0
    def dfs(left):
        nonlocal nodes
        if not left:return []
        nodes+=1
        if nodes>nodelimit:raise TimeoutError
        scan=left;best=None
        while scan:
            bit=scan&-scan;scan-=bit
            opts=[j for j in containing[bit.bit_length()-1] if candidates[j][0]&left==candidates[j][0]]
            if not opts:return None
            if best is None or len(opts)<len(best):best=opts
            if len(best)==1:break
        for j in best:
            result=dfs(left^candidates[j][0])
            if result is not None:return [j]+result
        return None
    try:sol=dfs((1<<len(group))-1)
    except TimeoutError:return 'budget',nodes,[]
    if sol is None:return 'exhausted',nodes,[]
    return 'sat',nodes,[[group[i] for i in candidates[j][1]] for j in sol]
if __name__=='__main__':
    for a in map(int,sys.argv[1:]):
        docs=[];records=[]
        for (end,d),group in sorted(groups(a).items()):
            if a>=6 and len(group)>160:
                records.append((end,d,len(group),'size_limit',0));continue
            status,nodes,paths=solve(a,group,3000)
            records.append((end,d,len(group),status,nodes))
            if paths:docs.append(dict(end=end,D=d,paths=paths))
        Path(f'glue{a}.json').write_text(json.dumps(docs,separators=(',',':')))
        Path(f'glue{a}_log.json').write_text(json.dumps(records))
        print(a,{s:sum(r[3]==s for r in records) for s in sorted({r[3] for r in records})},flush=True)
