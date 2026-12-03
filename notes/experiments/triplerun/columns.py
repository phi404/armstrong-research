from engine import solve
from itertools import combinations
import sys,json,time
from pathlib import Path

if __name__=='__main__':
    for a in map(int,sys.argv[1:]):
        v=list(combinations(range(a),3))
        t=time.monotonic()
        try:p=solve(a,v,6)
        except RuntimeError as e:print(a,str(e),flush=True);continue
        Path(f'column{a}.json').write_text(json.dumps(p,separators=(',',':')))
        print(a,len(p),round(time.monotonic()-t,3),flush=True)
