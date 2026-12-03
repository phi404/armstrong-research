"""Independently enumerate target sets; compare all edges and cuts."""
import json
from collections import Counter
from itertools import combinations,combinations_with_replacement,product,permutations
from math import gcd
from ribbons import triangle,insert,empty


def check(a):
    # D empty iff the final bar is in the first block, or sum(x[1:])<=2.
    ends=[s for s in range(1,(a-1)**2+1) if gcd(a,s)==1]
    want=set()
    for k in range(3):
        for positions in combinations_with_replacement(range(1,a-1),k):
            w=[0]*(a-1)
            for i in positions:w[i]+=1
            for w[0] in range(a):want.add(tuple(w))
    if a<=7:
        brute=set()
        for x in product(range(a),repeat=a-1):
            b=-1;word=[]
            for z in reversed(x[1:]):
                b+=1+z;word.append(b%a)
            if all(i<j for i,j in zip(word,word[1:])):brute.add(x)
        assert brute==want
    size=len(want);total=0
    for (l,h),row in empty(a):
        assert h in ends and l==(0 if h==1 else ends[ends.index(h)-1]+1)
        assert len(row)==a
        for i,x in enumerate(row):
            want.remove(x)
            assert l<=sum(x)<=h
            if i:
                d=[sum(x[j:])-sum(row[i-1][j:]) for j in range(a-1)]
                assert sorted(d)==[0]*(a-2)+[1]
        total+=1
    assert not want
    return size,total


def exact(n):
    # Independent enumeration by compatible matchings of consecutive diagonals.
    # The state lists path ages in spatial order, canonical under relabelling.
    L=n if n%2 else n-1
    states={ (1,):1 }
    for t in range(1,2*n-3):
        lo=max(0,t-n+1);nxt=list(range(max(0,t-n+2),(t)//2+1))
        after=Counter()
        for ages,count in states.items():
            live=[(lo+j,h) for j,h in enumerate(ages) if h<L]
            for targets in combinations(nxt,len(live)):
                if any(v-u not in (0,1) for (u,_),v in zip(live,targets)):continue
                values=dict((v,h+1) for (_,h),v in zip(live,targets))
                after[tuple(values.get(v,1) for v in nxt)]+=count
        states=after
    return sum(c for ages,c in states.items() if all(h==L for h in ages))

if __name__=='__main__':
    from math import factorial,comb
    from time import monotonic
    t=monotonic();sizes=[check(a) for a in range(3,34)]
    small=[]
    for n in range(3,13):
        m=n//2
        result=exact(n)
        assert result==factorial(m)
        small.append(result)
        for order in permutations(range(m)):
            seen=set()
            for row in triangle(n,order):
                assert len(row)==(n if n%2 else n-1)
                for j,v in enumerate(row):
                    assert v not in seen and 0<=v[0]<v[1]<n
                    seen.add(v)
                    if j:assert tuple(b-a for a,b in zip(row[j-1],v)) in ((0,1),(1,0))
            assert len(seen)==comb(n,2)
    states=0
    for n in range(1,15):
        for k in range(1,n+1):
            expected=set(product(combinations_with_replacement(range(n-k+1),k),range(k)))
            states+=len(expected)
            for fixed,row in insert(n,k):
                assert len(row)==n
                for j,(w,h) in enumerate(row):
                    expected.remove((w,h))
                    assert w[:h]+w[h+1:]==fixed
                    if j:
                        v,i=row[j-1];delta=[b-a for a,b in zip(v,w)]+[h-i]
                        assert min(delta)>=0 and sum(delta)==1
            assert not expected
    print(json.dumps(dict(empty_a=[3,33],empty_points=sum(s for s,n in sizes),
         empty_chains=sum(n for s,n in sizes),direct_counts_n3_to_12=small,
         marked_points=states,seconds=round(monotonic()-t,3))))
