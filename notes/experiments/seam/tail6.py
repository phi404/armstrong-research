"""Recover a six-vertex ribbon in a residual tail of arbitrary allowed size."""
from itertools import combinations
from functools import lru_cache
from audit import data

@lru_cache(None)
def index(U,r):
    return {tuple(x):row for row in data('T'+''.join(map(str,U))+'_'+str(r)+'.json') for x in row}

def dual(v):
    return tuple(sorted(5-i for i in set(range(6))-set(v)))

def ribbon(a,b,v):
    if a%6 or b%6 or len(v)!=b-1 or v[0]>=a-b or v[-1]<a-2:raise ValueError('precondition')
    blocks=[tuple(i%6 for i in v if i//6==j) for j in range(a//6)]
    J=list(range(len(blocks)-1))
    for j in J:
        if len(blocks[j]) in (1,5):
            line=[(i,) for i in range(6)]
            if len(blocks[j])==5:line=[dual(w) for w in line]
            return [tuple(6*s+u for s,w in enumerate(blocks) for u in (z if s==j else w)) for z in line]
    J=sorted((j for j in J if len(blocks[j]) not in (0,6)),key=lambda j:(len(blocks[j]),j))
    # Remove zero-sum consecutive runs until all partial sums are distinct.
    while True:
        pos={0:0};s=0
        for t,j in enumerate(J,1):
            s=(s+len(blocks[j]))%6
            if s in pos:
                del J[pos[s]:t]
                break
            pos[s]=t
        else:break
    # There can be nonconsecutive zero-sum subsets even now; at most five blocks remain.
    while True:
        gone=next((ids for k in range(1,len(J)+1) for ids in combinations(J,k)
                   if sum(len(blocks[j]) for j in ids)%6==0),None)
        if not gone:break
        J=[j for j in J if j not in gone]
    mixed=any(len(blocks[j])==3 for j in J) and any(len(blocks[j])!=3 for j in J)
    flip=None
    if mixed:
        e=next(j for j in J if len(blocks[j])!=3)
        J=[e,next(j for j in J if len(blocks[j])==3)]
        if len(blocks[e])==4:flip=e
        U=(2,3);r=0
    else:
        U=tuple(len(blocks[j]) for j in J);r=len(blocks[-1])
        J.append(len(blocks)-1)
    signature=tuple(x for j in J for x in (dual(blocks[j]) if j==flip else blocks[j]))
    out=[]
    for state in index(U,r)[signature]:
        cursor=0;new=list(blocks)
        for j in J:
            k=2 if j==flip else len(blocks[j])
            w=state[cursor:cursor+k];cursor+=k
            new[j]=dual(w) if j==flip else w
        out.append(tuple(6*s+u for s,w in enumerate(new) for u in w))
    return out
if __name__=='__main__':
    import random
    rng=random.Random(1201);num=0
    for a,b in [(12,6),(18,6),(18,12),(30,12),(60,36),(120,72)]:
        cases=list(combinations(range(12),5)) if a==12 else (tuple(sorted(rng.sample(range(a),b-1))) for _ in range(500))
        for v in cases:
            if v[0]>=a-b or v[-1]<a-2:continue
            row=ribbon(a,b,v)
            assert len(row)==6 and v in row
            for j,w in enumerate(row):
                assert w[0]<a-b and w[-1]>=a-2 and ribbon(a,b,w)==row
                if j:assert sorted(y-x for x,y in zip(row[j-1],w))==[0]*(b-2)+[1]
            num+=1
    print('tail6 checked inputs',num)
