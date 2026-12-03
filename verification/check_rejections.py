"""Deliberately damaged certificates in temporary copies must be rejected."""
import importlib.util
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
base = Path(__file__).resolve().parent/'core'
spec = importlib.util.spec_from_file_location('audit',base/'verify.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
with TemporaryDirectory() as temp:
    audit.D = Path(temp)
    name = 'bridge_10_5_0-0-0-0.json'
    clean = json.loads((base/'cert'/name).read_text())
    for damage in ('missing chain','duplicate chain','reversed edge','noninteger'):
        rows = [r.copy() for r in clean]
        if damage == 'missing chain': rows.pop()
        if damage == 'duplicate chain': rows[0] = rows[1]
        if damage == 'reversed edge': rows[0].reverse()
        if damage == 'noninteger': rows[0][0] = float(rows[0][0])
        (audit.D/name).write_text(json.dumps(rows))
        try: audit.bridge(10,5,(0,0,0,0))
        except (KeyError,ValueError): print('rejected',damage)
        else: raise SystemExit('invalid certificate accepted')
