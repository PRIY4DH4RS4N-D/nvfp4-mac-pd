"""Validate data integrity separately from physical closure. Exit 2 for violations."""
import json
import math
import sys
from pathlib import Path

report=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'results/processed/baseline_ppa.json').read_text())
if report['missing'] or report['flow_status']!='final views saved':
    raise SystemExit('Incomplete data')
data={k:v['value'] for k,v in report['metrics'].items()}
issues={}
for k,v in data.items():
    if not math.isfinite(v):
        raise ValueError(k)
    if any(token in k for token in ('violation','error','vio__count','violating','disconnected','overflow')) and v:
        issues[k]=v
for kind in ('hold','setup'):
    key=f'timing__{kind}__ws'
    if data[key]<0:
        issues[key]=data[key]
if not 0<data['design__core__area']<data['design__die__area']:
    raise ValueError('invalid floorplan')
for prefix in ['total_']+(['vcd_total_'] if 'vcd_total_total' in data else []):
    if not math.isclose(data[prefix+'total'],sum(data[prefix+k] for k in ('internal','switching','leakage')),rel_tol=1e-5):
        raise ValueError('power components disagree')
if not math.isclose(data['target_frequency']*1e6*256/data['cycles'],data['sustained_mac_rate']):
    raise ValueError('inconsistent throughput')
print(len(data),'metrics validated')
if issues:
    print('Physical exceptions:',issues)
    sys.exit(2)
