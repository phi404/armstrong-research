from window import ribbon
from itertools import combinations_with_replacement
from audit import check
for a,H in ((10,9),(14,3)):
    seen=set();paths=0
    for s in range(H+1):
        for pos in combinations_with_replacement(range(a-1),s):
            x=tuple(pos.count(i) for i in range(a-1))
            for z in (x,tuple(a-1-i for i in x)):
                if z in seen:continue
                row=ribbon(z);assert z in row
                check([tuple(sum(v[i:]) for i in range(a-1)) for v in row],a)
                for v in row:
                    assert v not in seen and ribbon(v)==row
                    seen.add(v)
                paths+=1
    print(a,len(seen),paths)
