from design import *
import shutil
from insertion_prev import insert
def standard(a,b):
    g=gcd(a,b)
    f=Path('cert')/f'X{a}_{b}.json'
    src=Path('../triplerun/cert')/f'X{a}_{b}_{g}.json'
    if not f.exists():
        if g in (b,a-b):
            dual=g!=b
            rows=[]
            for _,path in insert(a,g):
                row=[]
                for w,j in path:
                    v={x+i for i,x in enumerate(w)}
                    if dual:v=set(range(a))-v;j=g-1-j
                    row.append(tuple(sorted(v))+(j,))
                rows.append(row[::-1] if dual else row)
            f.write_text(json.dumps(rows,separators=(',',':')))
        elif (prev:=Path('../boundary/columns')/str(a)/f'{b}.json').exists() and g==1:
            paths=json.loads(prev.read_text())['paths']
            f.write_text(json.dumps([[list(reversed(v))+[0] for v in row] for row in paths],separators=(',',':')))
        elif src.exists():shutil.copyfile(src,f)
        else:f.write_text(json.dumps(solve(a,[u+(j,) for u in combinations(range(a),b) for j in range(g)],8)))
def tail(a,b):
    return [v for v in combinations(range(a),b-1) if v[-1]>=a-2 and v[0]<a-b]
def run(a):
    for b in range(2,a+1):
        vs=tail(a,b);g=gcd(a,b);start=time.monotonic()
        if vs:
            try:
                standard(a,b)
                rows=[[v] for v in vs] if g==1 else solve(g,vs,5)
            except RuntimeError as e:print(a,b,len(vs),e,flush=True);continue
        else:rows=[]
        (Path('cert')/f'Y{a}_{b}.json').write_text(json.dumps(rows,separators=(',',':')))
        print(a,b,len(vs),len(rows),round(time.monotonic()-start,3),flush=True)
if __name__=='__main__':
    for a in map(int,sys.argv[1:]):run(a)
