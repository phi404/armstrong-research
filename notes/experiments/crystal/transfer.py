"""Transfer column paths to any word of length 1,...,a-1, preserving its stable order."""
import itertools
import json
from pathlib import Path

def load_columns(a, directory):
    tables={}
    for r in range(1,a):
        name=','.join(['1']*r)+'.json'
        doc=json.loads((Path(directory)/name).read_text())
        if doc['a']!=a or doc['shape']!=[1]*r:raise ValueError('shape')
        index={}
        for path in doc['paths']:
            p=tuple(tuple(reversed(v)) for v in path)
            if len(p)!=a:raise ValueError('length')
            for j,u in enumerate(p):
                if u in index:raise ValueError('overlap')
                if j:
                    delta=[y-x for x,y in zip(p[j-1],u)]
                    if sorted(delta)!=[0]*(r-1)+[1]:raise ValueError('edge')
                index[u]=p
        if set(index)!=set(itertools.combinations(range(a),r)):raise ValueError('subset universe')
        tables[r]=index
    return tables

def path_through(w,a,columns):
    # pi sorts equal letters by their fixed position. Strict ties at descents of pi.
    pi=sorted(range(len(w)),key=lambda i:(w[i],-i))
    offset=[0]
    for i,j in zip(pi,pi[1:]):
        offset.append(offset[-1]+int(i>j))
    subset=tuple(w[i]+b for i,b in zip(pi,offset))
    first=tuple(x for x in subset if x<a);tail=subset[len(first):]
    answer=[]
    for seq in columns[len(first)][first]:
        word=[0]*len(w)
        for i,b,x in zip(pi,offset,seq+tail):word[i]=x-b
        answer.append(tuple(word))
    return tuple(answer)

if __name__=='__main__':
    import sys
    a=7;cols=load_columns(a,'cert')
    for k in range(1,a):
        seen=set();n=0;patterns=set()
        for w in itertools.product(range(a),repeat=k):
            if w in seen:continue
            path=path_through(w,a,cols);n+=1
            cmp=lambda z:tuple(z[i]>=z[i+1] for i in range(k-1))
            for j,v in enumerate(path):
                if v in seen or cmp(v)!=cmp(w) or any(not 0<=t<a for t in v):raise ValueError('vertex')
                if path_through(v,a,cols)!=path:raise ValueError('inconsistent path label')
                if j and sorted(y-x for x,y in zip(path[j-1],v))!=[0]*(k-1)+[1]:raise ValueError('move')
                seen.add(v);patterns.add(cmp(v))
        if len(seen)!=a**k:raise ValueError('incomplete')
        print(json.dumps(dict(k=k,words=len(seen),chains=n,patterns=len(patterns))),flush=True)
