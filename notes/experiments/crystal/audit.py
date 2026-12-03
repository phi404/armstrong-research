"""Check all stored straight crystal edges directly from tableaux and the two-letter signature."""
from itertools import product
from pathlib import Path
import json

def partitions(k,bound):
    if k==0:yield ()
    for j in range(1,min(k,bound)+1):
        for t in partitions(k-j,j):yield (j,)+t

def read_word(shape,values):
    rows=[];start=0
    for n in shape:
        rows.append(values[start:start+n]);start+=n
    if any(x>y for row in rows for x,y in zip(row,row[1:])):return
    if any(x>=y for row,nextrow in zip(rows,rows[1:]) for x,y in zip(row,nextrow)):return
    return sum(rows[::-1],())

def audit(k):
    expected={}
    for vals in product(range(7),repeat=k):
        # Shapes are enumerated independently of the graph generator below.
        for sh in shapes[k]:
            w=read_word(sh,vals)
            if w is not None:expected.setdefault(sh,set()).add(w)
    count=0;vertices=0
    for sh,wanted in expected.items():
        name=','.join(map(str,sh))
        obj=json.loads(Path(f'cert/{name}.json').read_text())
        if obj['a']!=7 or tuple(obj['shape'])!=sh:raise ValueError('shape')
        for row in obj['paths']:
            if len(row)!=7:raise ValueError('length')
            for j,raw in enumerate(row):
                w=tuple(raw);wanted.remove(w);vertices+=1
                if j:
                    changed=[i for i,(s,t) in enumerate(zip(old,w)) if s!=t]
                    if len(changed)!=1:raise ValueError('not one letter')
                    i=changed[0];c=old[i]
                    if w[i]!=c+1:raise ValueError('not one level')
                    indices=[m for m,v in enumerate(old) if v in (c,c+1)]
                    while True:
                        for h in range(len(indices)-1):
                            if old[indices[h]]>old[indices[h+1]]:
                                del indices[h:h+2];break
                        else:break
                    if i!=max(m for m in indices if old[m]==c):raise ValueError('signature')
                old=w
            count+=1
        if wanted:raise ValueError('incomplete')
    return dict(size=k,shapes=len(expected),vertices=vertices,chains=count)
if __name__=='__main__':
    shapes={k:list(partitions(k,k)) for k in range(1,7)}
    for k in shapes:print(json.dumps(audit(k)),flush=True)
