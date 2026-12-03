"""Independent analytic slice census and a concrete carry in the released witness."""
from math import comb, gcd
from pathlib import Path
import json
import sys
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / 'core'))
from decoder import ribbon

def prefix(a, h):
    # Bounded weak compositions of sum at most h, by inclusion-exclusion.
    d = a - 1
    return sum((-1)**j * comb(d,j) * comb(h-a*j+d,d)
               for j in range(min(d,h//a)+1))

def check_counts():
    for line in (root/'replay/census.jsonl').read_text().splitlines():
        data=json.loads(line)
        a=data['a']
        ends=[s for s in range(1,(a-1)**2+1) if gcd(s,a)==1]
        rows=data['slices']
        if len(rows)!=len(ends):
            raise ValueError('missing slice')
        for row,old,new in zip(rows,[-1]+ends,ends):
            size=prefix(a,new)-prefix(a,old)
            if (row['lo'],row['hi'],row['points'],a*row['ribbons'])!=(old+1,new,size,size):
                raise ValueError((a,old,new))
        print('bounded compositions:',a,len(ends),'slices')

def check_example():
    start=(1,1,1,1,6,0,0,0,0)
    path=ribbon(start)
    first=(1,1,0,1,6,1,0,0,0)
    second=(1,1,0,1,5,2,0,0,0)
    if len(path)!=10 or (first,second) not in zip(path,path[1:]):
        raise ValueError('worked example differs from certificate')
    print('worked example: 10-point path and carry verified')

if __name__=='__main__':
    check_counts()
    check_example()
