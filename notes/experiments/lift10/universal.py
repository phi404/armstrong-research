"""Run additional local tests independent of a choice of small-box certificate."""
from itertools import product
from concurrent.futures import ProcessPoolExecutor
import sys
from search_slabs import form,task
def all_words(a):
    g={10:5,12:3}[a]
    for k in range(g,a,2*g):
        for off in range(0,a,g):
            for w in product(range(off,off+g-1),repeat=g-1):
                yield form(a,k,w)
if __name__=='__main__':
    tasks=sorted(set(all_words(10))|set(all_words(12)))
    print('universal templates',len(tasks),flush=True)
    with ProcessPoolExecutor(5) as pool:
        for ans in pool.map(task,[(x,int(sys.argv[1])) for x in tasks]):
            if ans:print(*ans,flush=True)
