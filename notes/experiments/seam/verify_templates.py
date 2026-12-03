"""Independent six-site certificate checks, including the finite residue reduction."""
from itertools import combinations,product
from collections import deque
from audit import check_file
def templates():
    expect={((),5),((2,),3),((2,2),1),((2,3),0),((3,),2),((4,),1),((4,4),3)}
    todo=[()];obs=set()
    while todo:
        w=todo.pop()
        # Any zero-sum submultiset can be discarded with its coordinates fixed.
        residues={0}
        for k in w:
            if (-k)%6 in residues:break
            residues|={(v+k)%6 for v in residues}
        else:
            if 3 in w and any(i!=3 for i in w):obs.add(((2,3),0))
            else:obs.add((w,(-1-sum(w))%6 or 6))
            if len(w)<6:todo.extend(w+(k,) for k in (2,3,4) if not w or k>=w[-1])
    assert obs==expect
    total=0
    for U,r in expect:
        fac=[list(combinations(range(6),k)) for k in U]
        if r:fac.append([v for v in combinations(range(6),r) if 4 in v or 5 in v])
        pts={tuple(i for v in p for i in v) for p in product(*fac)}
        total+=len(pts)
        check_file('T'+''.join(map(str,U))+'_'+str(r)+'.json',pts,6)
    print('six-site templates',len(expect),'vertices',total)
if __name__=='__main__':templates()
