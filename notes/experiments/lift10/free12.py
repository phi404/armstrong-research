"""Check templates for arbitrary two successive carry directions on 12 sites."""
from itertools import product
from concurrent.futures import ProcessPoolExecutor
from search_slabs import form,task
import sys
if __name__=='__main__':
    tasks=sorted({form(12,k,w) for w in product(range(11),repeat=2) for k in (3,9)})
    print('free12 templates',len(tasks),flush=True)
    with ProcessPoolExecutor(3) as pool:
        for ans in pool.map(task,[(x,int(sys.argv[1])) for x in tasks]):
            if ans:print(*ans,flush=True)
