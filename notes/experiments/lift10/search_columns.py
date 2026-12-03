from itertools import combinations
from pathlib import Path
import json,sys,time
from engine import solve
if __name__=='__main__':
    a,k,secs=map(int,sys.argv[1:])
    vs=list(combinations(range(a),k))
    start=time.monotonic()
    try:
        paths=solve(a,vs,secs)
        Path(f'cert/col{a}_{k}.json').write_text(json.dumps(paths,separators=(',',':')))
        result=len(paths)
    except RuntimeError as exc:result=str(exc)
    print(a,k,len(vs),result,round(time.monotonic()-start,2),flush=True)
