import json
from ribbons import empty
from pathlib import Path

def main():
    for a in (10,15):
        rows=[dict(interval=span,path=path) for span,path in empty(a)]
        Path(f'empty{a}.json').write_text(json.dumps(rows,separators=(',',':')))
if __name__=='__main__':main()
