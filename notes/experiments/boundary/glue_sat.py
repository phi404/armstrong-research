"""Optional Z3 edge/phase encoding adapted from the previous column-transfer experiment."""
import ctypes as C
import itertools,json,time,sys
from collections import Counter,defaultdict
from pathlib import Path
from glue import groups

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
    result=fn('model_to_string',S,P,P)(ctx,m).decode()
    fn('del_context',None,P)(ctx)
    return result

def solve(a,vertices,secs):
    present=set(vertices);edges=[]
    for x in vertices:
        for j in range(a-1):
            y=list(x);y[j]+=1
            if j:y[j-1]-=1
            if tuple(y) in present:edges.append((x,tuple(y)))
    rank=lambda x:sum(i*v for i,v in enumerate(x,1))
    ranks=Counter(map(rank,vertices));births={}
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
        phase[w]={i:f'p{j}_{i}' for i in range(a) if births.get(rank(w)-i,0)>0}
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
    return paths


if __name__=='__main__':
    a=int(sys.argv[1]);seconds=int(sys.argv[2])
    target=Path(f'glue{a}_sat.json')
    docs=json.loads(Path(f'glue{a}.json').read_text())
    if target.exists():docs=json.loads(target.read_text())
    done={(r['end'],r['D']) for r in docs}
    for (end,d),v in sorted(groups(a).items(),key=lambda kv:len(kv[1])):
        if (end,d) in done:continue
        start=time.monotonic()
        try:
            paths=solve(a,v,seconds)
        except RuntimeError as e:
            print(end,d,len(v),e,flush=True);continue
        docs.append(dict(end=end,D=d,paths=paths))
        target.write_text(json.dumps(docs,separators=(',',':')))
        print(end,d,len(v),'sat',round(time.monotonic()-start,2),flush=True)
