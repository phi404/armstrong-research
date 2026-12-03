"""Make the existing outer windows for a=12 from the same local head certificates."""
from build import *
def run_outer(a):
    ends=[i for i in range(1,a) if gcd(i,a)==1]
    for c,h in zip(ends,ends[1:]):
        for b in range(2,h+1):
            l=c+1;g=gcd(a,b)
            vs=[v for v in combinations(range(h-1),b-1) if v[-1]>=l-2]
            try:
                standard(a,b)
                rows=[[v] for v in vs] if g==1 else solve(g,vs,6)
            except RuntimeError as e:print(l,h,b,e,flush=True);continue
            (Path('cert')/f'O{a}_{l}_{h}_{b}.json').write_text(json.dumps(rows,separators=(',',':')))
            print(l,h,b,len(rows),flush=True)
if __name__=='__main__':run_outer(12)
