"""Read the previous archive without modifying it; check edges, cuts, directions and D."""
from itertools import accumulate,product
from math import gcd
from pathlib import Path
import hashlib,json,sys,zipfile

def verify(doc,a,strong):
    box=set(product(range(a),repeat=a-1))
    ends=[i for i in range(1,(a-1)**2+1) if gcd(i,a)==1]
    assert doc['a']==a and len(doc['slices'])==len(ends)
    lo=0;total=mixed=0
    for part,end in zip(doc['slices'],ends):
        assert (part['lo'],part['hi'])==(lo,end)
        for row in part['ribbons']:
            assert len(row)==a
            prev=None;ds=set();dirs=[]
            for v in row:
                x=tuple(v);box.remove(x)
                assert lo<=sum(x)<=end
                y=list(accumulate(reversed(x)))
                w=[(z+i)%a for i,z in enumerate(y[:-1])]
                ds.add(tuple(u>=v for u,v in zip(w,w[1:])))
                if prev is not None:
                    delta=[b-c for b,c in zip(y,prev)]
                    assert min(delta)>=0 and sum(delta)==1
                    dirs.append(delta.index(1))
                prev=y
            if strong: assert len(set(dirs))==a-1
            total+=1;mixed+=len(ds)>1
        lo=end+1
    assert not box
    return dict(a=a,ribbons=total,points=total*a,requested_distinct=strong,mixed_D=mixed)

if __name__=='__main__':
    with zipfile.ZipFile(sys.argv[1]) as z:
        for name in ('a3','a4','a5','a6','a6_distinct'):
            data=z.read('certificates/'+name+'.json')
            print(json.dumps(dict(file=name,sha256=hashlib.sha256(data).hexdigest(),
                                  **verify(json.loads(data),int(name[1]),'distinct' in name))))
