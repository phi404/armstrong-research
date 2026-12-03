"""Full expansion of the 10 seam in original coordinates; repeatable samples for large cases."""
from lift import parts
from math import comb
from itertools import combinations_with_replacement
from random import Random
def check(a):
    forbidden=set()
    for i in range(a-1):
        base=[0]*(a-1);base[i]=a
        forbidden.add(tuple(tuple(x+int(j==k) for k,x in enumerate(base)) for j in range(-1,a-1)))
    seen=set();rows=0
    for b in range(2,a+1):
        for excl,row in parts(a,b):
            if excl:
                forbidden.remove(tuple(row));continue
            rows+=1
            assert len(row)==a
            for j,x in enumerate(row):
                assert 0<=min(x)<=max(x)<a and a<=sum(x)<=a+1 and x not in seen
                seen.add(x)
                if j:
                    delta=[sum(x[i:])-sum(row[j-1][i:]) for i in range(a-1)]
                    assert sorted(delta)==[0]*(a-2)+[1]
    assert not forbidden
    assert len(seen)==sum(comb(s+a-2,a-2) for s in (a,a+1))-a*(a-1)
    print('original full',a,len(seen),rows)
if __name__=='__main__':check(10)
