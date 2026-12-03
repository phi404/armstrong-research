"""Generate a straight tableau crystal, then solve its equal-length path cover."""
import ctypes as C
import itertools
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

def successor(w,i):
    paired=0
    last=None
    for j,v in enumerate(w):
        if v==i+1: paired+=1
        if v==i:
            if paired: paired-=1
            else: last=j
    if last is not None: return w[:last]+(i+1,)+w[last+1:]

def graph(a,shape):
    root=tuple(i for i in reversed(range(len(shape))) for _ in range(shape[i]))
    seen={root}; queue=[root]; edges=[]
    for w in queue:
        for i in range(a-1):
            v=successor(w,i)
            if v is not None:
                edges.append((w,v))
                if v not in seen:
                    seen.add(v);queue.append(v)
    return sorted(seen),edges

def model(symbols,clauses,secs):
    lib=C.CDLL('libz3.so.4'); P=C.c_void_p; S=C.c_char_p
    def fn(name,ret,*args):
        f=getattr(lib,'Z3_'+name);f.restype=ret;f.argtypes=args;return f
    ctx=fn('mk_context',P,P)(fn('mk_config',P)())
    solver=fn('mk_solver_from_tactic',P,P,P)(ctx,fn('mk_tactic',P,P,S)(ctx,b'sat'))
    fn('solver_inc_ref',None,P,P)(ctx,solver)
    params=fn('mk_params',P,P)(ctx)
    fn('params_inc_ref',None,P,P)(ctx,params)
    for name,value in [('timeout',secs*1000),('random_seed',23)]:
        key=fn('mk_string_symbol',P,P,S)(ctx,name.encode())
        fn('params_set_uint',None,P,P,P,C.c_uint)(ctx,params,key,value)
    fn('solver_set_params',None,P,P,P)(ctx,solver,params)
    spec='\n'.join([f'(declare-const {n} Bool)' for n in sorted(symbols)]+clauses)
    fn('solver_from_string',None,P,P,S)(ctx,solver,spec.encode())
    result=fn('solver_check',C.c_int,P,P)(ctx,solver)
    if result!=1: raise RuntimeError({0:'timeout/unknown',-1:'unsat'}[result])
    m=fn('solver_get_model',P,P,P)(ctx,solver)
    return fn('model_to_string',S,P,P)(ctx,m).decode()

def solve(a,shape,secs):
    vertices,edges=graph(a,shape)
    ranks=Counter(map(sum,vertices));births={}
    for r in range(max(ranks)+1):
        births[r]=ranks[r]-sum(births.get(r-i,0) for i in range(1,a))
    symbols=set(); clauses=[]
    def clause(*names):
        lits=[]
        for n in names:
            symbol=n.lstrip('-');symbols.add(symbol)
            lits.append('(not '+symbol+')' if n.startswith('-') else symbol)
        clauses.append('(assert (or '+' '.join(lits)+'))')
    def exclusive(names):
        for u,v in itertools.combinations(names,2):clause('-'+u,'-'+v)
    incoming=defaultdict(list);outgoing=defaultdict(list);phase={}
    for j,w in enumerate(vertices):
        phase[w]={i:f'p{j}_{i}' for i in range(a) if births.get(sum(w)-i,0)>0}
        ns=list(phase[w].values());clause(*ns);exclusive(ns)
    for j,(u,v) in enumerate(edges):
        e=f'e{j}';outgoing[u].append(e);incoming[v].append(e)
        for i,p in phase[u].items():
            q=phase[v].get(i+1);clause('-'+e,'-'+p,*([q] if q else []))
        for i,p in phase[v].items():
            q=phase[u].get(i-1);clause('-'+e,'-'+p,*([q] if q else []))
    for w in vertices:
        for adj,i in [(incoming[w],0),(outgoing[w],a-1)]:
            ns=adj+([phase[w][i]] if i in phase[w] else [])
            clause(*ns);exclusive(ns)
    import re
    out=model(symbols,clauses,secs)
    arcs=[edges[int(j)] for j in re.findall(r'\be(\d+) -> true\b',out)]
    if len(arcs)!=len(vertices)*(a-1)//a:raise ValueError('model')
    nxt=dict(arcs);end={v for _,v in arcs};paths=[]
    for w in vertices:
        if w not in end:
            path=[w]
            while w in nxt:
                w=nxt[w];path.append(w)
            paths.append(path)
    return dict(a=a,shape=shape,paths=paths)

if __name__=='__main__':
    shape=list(map(int,sys.argv[1].split(',')));a=int(sys.argv[3]) if len(sys.argv)>3 else 7
    folder=Path('cert' if a==7 else f'col{a}');folder.mkdir(exist_ok=True)
    t=time.monotonic();d=solve(a,shape,int(sys.argv[2]))
    (folder/(sys.argv[1]+'.json')).write_text(json.dumps(d,separators=(',',':')))
    print(shape,len(d['paths']),round(time.monotonic()-t,3),flush=True)
