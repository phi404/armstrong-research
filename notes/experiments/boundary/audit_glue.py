"""Independent verifier for D-preserving explicit original-coordinate certificates."""
import json,sys
from pathlib import Path
from math import gcd
from itertools import accumulate,product
from bisect import bisect_left
from collections import defaultdict

def verify(a,filename):
    ends=[n for n in range(1,(a-1)**2+1) if gcd(a,n)==1]
    bins=defaultdict(set)
    for x in product(range(a),repeat=a-1):
        prefix=list(accumulate(reversed(x)))
        key=[(v+i)%a for i,v in enumerate(prefix[:-1])]
        d=''.join(str(int(u>=v)) for u,v in zip(key,key[1:]))
        bins[ends[bisect_left(ends,sum(x))],d].add(x)
    parts=len(bins);total=0;paths=0
    for part in json.loads(Path(filename).read_text()):
        expected=bins.pop((part['end'],part['D']))
        for row in part['paths']:
            if len(row)!=a:raise ValueError('length')
            old=None
            for z in row:
                x=tuple(z);expected.remove(x)
                v=tuple(accumulate(reversed(x)))
                if old:
                    delta=[t-s for s,t in zip(old,v)]
                    if sum(delta)!=1 or min(delta)<0:raise ValueError('cover')
                old=v;total+=1
            paths+=1
        if expected:raise ValueError('incomplete part')
    return dict(a=a,total_parts=parts,verified_parts=parts-len(bins),points=total,paths=paths,complete=not bins)
if __name__=='__main__':
    for f in sys.argv[1:]:
        a=int(Path(f).name.split('glue')[1].split('.')[0].split('_')[0])
        print(json.dumps(verify(a,f)))
