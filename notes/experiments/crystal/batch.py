from pathlib import Path
import subprocess,sys
def partitions(n,m):
    if n==0: yield []
    for v in range(min(n,m),0,-1):
        for tail in partitions(n-v,v):yield [v]+tail
if __name__=='__main__':
    Path('cert').mkdir(exist_ok=True)
    for n in range(1,7):
        for p in partitions(n,n):
            subprocess.run([sys.executable,'search.py',','.join(map(str,p)),'70'],check=True)
