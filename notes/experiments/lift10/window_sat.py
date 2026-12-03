"""Bounded rank-window SAT with a binary encoding of the rank of the path origin modulo n."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json,re,sys,time
from engine import model
def run(a,k,window,step,sec):
    vertices=list(combinations(range(a),k));ident={v:i for i,v in enumerate(vertices)}
    ranks=[sum(x)-k*(k-1)//2 for x in vertices];R=max(ranks)
    counts=Counter(ranks);born={}
    for r in range(R+1):born[r]=counts[r]-sum(born.get(r-j,0) for j in range(1,a))
    succ=[[] for _ in vertices];pred=[[] for _ in vertices]
    for i,v in enumerate(vertices):
        for j in range(k):
            w=list(v);w[j]+=1;t=ident.get(tuple(w))
            if t is not None:succ[i].append(t);pred[t].append(i)
    width=(a-1).bit_length()
    def bit(i,j):return f'b{i}_{j}'
    def lit(i,j,v):return bit(i,j) if (v>>j)&1 else '-'+bit(i,j)
    def inv(x):return x[1:] if x.startswith('-') else '-'+x
    pinned={};links={};L=0;start=time.monotonic()
    while L<=R:
        H=min(R,L+window);cut=H if H==R else L+step
        active=[i for i,r in enumerate(ranks) if L<=r<=H]
        sym=set();clauses=[]
        def clause(*t):
            sym.update(x.lstrip('-') for x in t)
            clauses.append('(assert (or '+' '.join('(not '+x[1:]+')' if x.startswith('-') else x for x in t)+'))')
        def exactly_one(ns):
            clause(*ns)
            for u,v in combinations(ns,2):clause('-'+u,'-'+v)
        def arc(i,j):return f'e{i}_{j}'
        for i in active:
            r=ranks[i]
            for pat in range(1<<width):
                if pat>=a or not born.get(r-(r-pat)%a,0):
                    clause(*(inv(lit(i,b,pat)) for b in range(width)))
            if i in pinned:
                for b in range(width):clause(lit(i,b,pinned[i]))
            for flag,pat,degs,enabled in [(f's{i}',r%a,[arc(j,i) for j in pred[i]],r>L or L==0),
                                          (f't{i}',(r+1)%a,[arc(i,j) for j in succ[i]],r<H or H==R)]:
                if not enabled:continue
                ls=[lit(i,b,pat) for b in range(width)]
                for x in ls:clause('-'+flag,x)
                clause(flag,*(inv(x) for x in ls))
                exactly_one(degs+[flag])
            if r<H:
                for j in succ[i]:
                    e=arc(i,j)
                    for b in range(width):
                        x=bit(i,b);y=bit(j,b)
                        clause('-'+e,'-'+x,y);clause('-'+e,x,'-'+y)
        try:result=model(sym,clauses,sec)
        except RuntimeError as err:
            print('halt',L,H,str(err),round(time.monotonic()-start,2),flush=True);return
        truth=set(re.findall(r'\b([a-z]\d+(?:_\d+)?) -> true\b',result))
        for i in active:
            if ranks[i]<cut:
                for j in succ[i]:
                    if arc(i,j) in truth:links[i]=j
        print('range',L,H,'commit',cut,round(time.monotonic()-start,2),flush=True)
        if cut==R:break
        pinned={i:sum(1<<b for b in range(width) if bit(i,b) in truth) for i in active if ranks[i]==cut}
        L=cut
    stops=set(links.values());rows=[];unseen=set(range(len(vertices)))
    for i in range(len(vertices)):
        if i in stops:continue
        row=[]
        while True:
            unseen.remove(i);row.append(vertices[i])
            if i not in links:break
            i=links[i]
        assert len(row)==a
        rows.append(row)
    assert not unseen
    Path(f'cert/col{a}_{k}.json').write_text(json.dumps(rows,separators=(',',':')))
    print('complete',len(rows))
if __name__=='__main__':run(*map(int,sys.argv[1:]))
