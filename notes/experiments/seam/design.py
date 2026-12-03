from itertools import combinations
from math import gcd
from pathlib import Path
import json,sys,time
from engine import solve

def encode(x):
    a=len(x)+1
    p=-1;bars=[]
    for z in x[:0:-1]:
        p+=1+z;bars.append(p)
    u=tuple(sorted(a-1-i for i in set(range(a))-set(bars)))
    v=tuple(i-a for i in bars if i>=a)+(sum(x)-2,)
    return u,v

def forbidden(a):
    for i in range(a-1):
        x=[0]*(a-1);x[i]=a
        yield [encode(tuple(c+int(j==k) for k,c in enumerate(x))) for j in range(-1,a-1)]
if __name__=='__main__':
    for row in forbidden(10):print([len(u) for u,v in row],row[0],row[-1])
