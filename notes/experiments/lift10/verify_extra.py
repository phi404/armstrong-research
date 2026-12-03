from itertools import product
from verify import bridge
for a,p in [(10,5),(12,3)]:
    labels=set();words=set()
    for offset in range(0,a,p):
        moves=range(offset,offset+p-1) if a==10 else range(a-1)
        words.update(product(moves,repeat=p-1))
    for k in range(p,a,2*p):
        for w in words:labels.add(bridge(a,k,w))
    print(a,'words',len(words),'distinct files',len(labels))
