"""Exact rank polynomials for fixed weak descents, without enumerating words.
Store nonnegative coefficients in fixed-size base-256 blocks for the prefix DP.
The final polynomial division uses ordinary signed integers coefficient by coefficient.
"""
from collections import Counter
from math import gcd
import sys,json

def run(p, observe=None):
    k=p-2
    width=max(1,(p**k).bit_length()//8+1)
    bits=8*width
    cuts=[]
    lo=0
    for hi in range(1,(p-1)**2+1):
        if gcd(hi,p)==1:
            cuts.append((lo,hi))
            lo=hi+1
    counts=Counter()
    first=None
    def visit(vals,pattern):
        nonlocal first
        if len(pattern)<k-1:
            total=sum(vals);left=0;up=[];down=[]
            for v,n in enumerate(vals):
                up.append(left<<(bits*v))
                down.append((total-left)<<(bits*v))
                left+=n
            visit(up,pattern+'<')
            visit(down,pattern+'>')
            return
        d=pattern.count('>')
        for lo,hi in cuts:
            if hi+k-1<p*d or lo+k-p>p*d+p-1:continue
            f=0
            for s in range(lo,hi+1):
                low=max(0,s+k-p-p*d);high=min(p-1,s+k-1-p*d)
                if low<=high:
                    f+=sum(vals[low:high+1])<<(bits*(s-lo))
            if not f:continue
            data=f.to_bytes((f.bit_length()+bits-1)//bits*width,'little')
            poly=[int.from_bytes(data[i:i+width],'little') for i in range(0,len(data),width)]
            if observe is not None:
                shift=lo-k*(k-1)//2+p*sum(k-i for i,v in enumerate(pattern,1) if v=='>')
                observe(lo,hi,pattern,{i+shift:v for i,v in enumerate(poly) if v})
            quotient=[]
            for i,v in enumerate(poly):
                quotient.append(v-(poly[i-1] if i else 0)+(quotient[i-p] if i>=p else 0))
            if any(quotient[-(p-1):]):raise ValueError(('remainder',pattern,lo,hi))
            if min(quotient)<0:
                counts['negative_quotients']+=1
                if first is None:first=(lo,hi,pattern,min(quotient))
            counts['nonempty_parts']+=1
            counts['points']+=sum(poly)
    visit([1<<(bits*v) for v in range(p)],'')
    assert counts['points']==p**(p-1)
    return dict(p=p,**counts,first_negative=first)
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):print(json.dumps(run(p)),flush=True)
