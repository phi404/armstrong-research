"""Original-coordinate audit of every rank in each weak-descent component."""
from bisect import bisect_left
from collections import Counter,defaultdict
from itertools import product
from math import gcd
import coarse
import json

def check(a):
    cuts=[s for s in range(1,(a-1)**2+1) if gcd(a,s)==1]
    hist=defaultdict(Counter)
    for x in product(range(a),repeat=a-1):
        s=sum(x)
        c=bisect_left(cuts,s)
        lo=0 if c==0 else cuts[c-1]+1
        bars=[sum(x[i:])+a-2-i for i in range(a-2,0,-1)]
        word=[v%a for v in bars]
        pattern=''.join('>' if u>=v else '<' for u,v in zip(word,word[1:]))
        hist[lo,cuts[c],pattern][sum(i*v for i,v in enumerate(x,1))]+=1
    ng=len(hist)
    def compare(lo,hi,word,rank):
        actual=hist.pop((lo,hi,word))
        if rank!=actual:raise ValueError('rank mismatch')
    coarse.run(a,compare)
    if hist:raise ValueError('missing parts')
    return dict(a=a,parts=ng,full_box=a**(a-1))

if __name__=='__main__':
    for a in range(3,8):print(json.dumps(check(a)))
