"""Partition a fixed-sum box with even, possibly unequal side lengths (the sufficient condition of the report)."""
from decoder import cols,small,template,subsets,ids,transform_bits
from math import gcd
from functools import cache
@cache
def admissible(lengths,H):
    a=len(lengths)
    p={10:5,12:3}[a]
    if any(n<=0 or n%2 for n in lengths) or H%2!=1:return False
    if any(n%(2*p) for i,n in enumerate(lengths) if i%p):return False
    residues={0}
    for n in lengths[::p]:
        residues|={(v+n)%p for v in residues}
    return H%p not in residues
def box_ribbon(x,lengths):
    a=len(x);H=sum(x);p={10:5,12:3}[a]
    if len(lengths)!=a or not admissible(tuple(lengths),H) or any(not 0<=t<n for t,n in zip(x,lengths)):
        raise ValueError('box hypotheses or point')
    y=tuple(t//2 for t in x);b=tuple(i for i,t in enumerate(x) if t%2);k=len(b)
    if gcd(a,k)==1:states=((y,v) for v in cols(a,k)[b])
    else:
        off=next(i for i in range(0,a,p) if sum(y[i:i+p])%p not in (0,lengths[i]//2%p))
        block=y[off:off+p];d=tuple(t%p for t in block);T=sum(d)
        layers=[]
        for v in small(p)[d[1:]]:
            live=(T-sum(v),)+v
            layers.append(y[:off]+tuple(t-r+z for t,r,z in zip(block,d,live))+y[off+p:])
        word=tuple(next(i for i in range(a-1) if u[i]>v[i]) for u,v in zip(layers,layers[1:]))
        m,mir,comp,paths=template(a,k,word);rev=mir!=comp
        j=layers.index(y);bits=subsets(a,m);n=len(bits)
        path=paths[(p-1-j if rev else j)*n+ids(a,m)[transform_bits(a,b,mir,comp)]]
        states=[]
        for z in (reversed(path) if rev else path):
            j,t=divmod(z,n)
            states.append((layers[p-1-j if rev else j],transform_bits(a,bits[t],mir,comp)))
    return tuple(tuple(2*t+int(i in v) for i,t in enumerate(layer)) for layer,v in states)
