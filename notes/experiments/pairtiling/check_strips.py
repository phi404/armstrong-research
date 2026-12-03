from math import gcd
from itertools import combinations,product
from product_chains import family
import json

def main():
    runs=states=0
    for n in range(2,13):
        for k in range(1,n):
            g=gcd(n,k)
            threshold=g*(k//g-1)*((n-k)//g-1)
            for d in range(1,2*n+1):
                try:paths=list(family(n,k,d))
                except ValueError:
                    assert d%g or (d<threshold and min(k,n-k)!=2)
                    continue
                assert d%g==0
                points=set(product(combinations(range(n),k),range(d)))
                states+=len(points);runs+=1
                for row in paths:
                    assert len(row)==n
                    for i,(x,h) in enumerate(row):
                        points.remove((x,h))
                        if i:
                            y,j=row[i-1]
                            delta=[v-u for u,v in zip(y,x)]+[h-j]
                            assert sorted(delta)==[0]*k+[1]
                assert not points
    print(json.dumps(dict(cases=runs,points=states)))
if __name__=='__main__':main()
