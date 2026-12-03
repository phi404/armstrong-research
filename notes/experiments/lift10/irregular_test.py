from boxes import box_ribbon,admissible
from random import Random
from functools import cache
import time
def run(widths,H):
    n=len(widths)
    @cache
    def count(i,t):
        if t<0:return 0
        if i==n:return int(t==0)
        return sum(count(i+1,t-v) for v in range(widths[i]))
    rng=Random(n*H);start=time.monotonic()
    for _ in range(500):
        t=H;point=[]
        for i in range(n):
            r=rng.randrange(count(i,t))
            for v in range(widths[i]):
                c=count(i+1,t-v)
                if r<c:break
                r-=c
            point.append(v);t-=v
        point=tuple(point);row=box_ribbon(point,widths)
        assert point in row and len(set(row))==n
        for x in row:
            assert sum(x)==H and all(0<=a<b for a,b in zip(x,widths))
            assert row==box_ribbon(x,widths)
        for x,y in zip(row,row[1:]):
            change=[b-a for a,b in zip(x,y)]
            i=change.index(-1);assert i<n-1 and change[i+1]==1 and change.count(0)==n-2
    print('irregular',widths,H,count(0,H),count(0,H)//n,'samples 500',round(time.monotonic()-start,3))
if __name__=='__main__':
    run((2,10,10,10,10,2,10,10,10,10),31)
    run((2,6,6,6,6,6,6,6,6,6,6,6),19)
    run((14,10,20,10,10,14,20,10,10,10),51) # H mod 5 = 1; subset sums are 0,4,3
