from itertools import combinations
from collections import defaultdict
from pathlib import Path
from engine import solve
import json,sys,time
for n in map(int,sys.argv[1:]):
    groups=defaultdict(list)
    for x,y,z in combinations(range(n),3):groups[min(y-x,z-y,n+x-z)].append((x,y,z))
    for d,vs in sorted(groups.items()):
        t=time.monotonic()
        try:rows=solve(n,vs,4)
        except RuntimeError as e:print(n,d,len(vs),str(e),flush=True);continue
        Path(f'paths{n}_{d}.json').write_text(json.dumps(rows,separators=(',',':')))
        print(n,d,len(vs),len(rows),round(time.monotonic()-t,3),flush=True)
