import json,sys,subprocess
from pathlib import Path
a=int(sys.argv[1]); folder=Path(f'col{a}');folder.mkdir(exist_ok=True)
for r in range(1,(a+1)//2):
    key=','.join(['1']*r)
    subprocess.run([sys.executable,'search.py',key,sys.argv[2],str(a)],check=True)
    data=json.loads((folder/(key+'.json')).read_text())
    twin=a-r
    def dual(word):return sorted(set(range(a))-set(word),reverse=True)
    (folder/( ','.join(['1']*twin)+'.json')).write_text(json.dumps(dict(a=a,shape=[1]*twin,
        paths=[[dual(w) for w in reversed(path)] for path in data['paths']]),separators=(',',':')))
