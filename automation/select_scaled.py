"""Promote validated 4×4 artifacts, retaining all per-run files and the first route."""
import json
import shutil
import sys
from pathlib import Path
from audit_run import audit

source=Path(sys.argv[1])
data=json.loads(source.read_text())
run=Path(data['run'])
assert run.name==source.stem
assert json.loads((run/'resolved.json').read_text())['DESIGN_NAME']=='nexus_fp4_top'
if audit(source):
    raise SystemExit('Physical exceptions block baseline selection')
for ext in ('.csv','.json'):
    root=Path('results/processed')
    if not (root/('scaled_initial'+ext)).is_file():
        raise SystemExit('Retain the original run before selection')
    shutil.copyfile(source.with_suffix(ext),root/('baseline_ppa'+ext))
print('Selected',run)
