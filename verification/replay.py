"""Replay all six cases from their archived certificates with the standard library."""
import json
from pathlib import Path
import subprocess
import sys
ROOT = Path(__file__).resolve().parent

def run(*args):
    result = subprocess.check_output([sys.executable, *args], cwd=ROOT, text=True)
    print(result, end='', flush=True)
    return result

if __name__ == '__main__':
    run('-I','-O','prior/verify.py','prior/a6_distinct.json','--distinct-directions')
    run('-I','-O','prior/verify_explicit.py','--a','7','prior/a7.json')
    run('-I','-O','prior/verify_blocks.py','prior/a8.json','8','2','--bits','--expand')
    run('-I','-O','prior/verify_blocks.py','prior/block9.json','9','3','--expand')
    observed = run('-I','-O','core/verify.py','10','12')
    expected = (ROOT/'replay/census.jsonl').read_text()
    if list(map(json.loads,observed.splitlines())) != list(map(json.loads,expected.splitlines())):
        raise ValueError('slice census mismatch')
    run('core/original.py')
    run('-I','check_rejections.py')
    run('-I','crosscheck.py')
    print('PASS: six complete finite cases')
