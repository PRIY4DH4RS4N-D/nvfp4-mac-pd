"""Collect a completed array run and its matching simulation."""
import csv
import json
import re
import sys
from pathlib import Path
from report_parser import parse

run=Path(sys.argv[1])
cfg=json.loads((run/'resolved.json').read_text())
top=cfg['DESIGN_NAME']
raw=top=='fp4_mac_array'
assert raw or top=='nexus_fp4_top'
rows=parse(run)
period=cfg['CLOCK_PERIOD']
sim=Path(sys.argv[2])
text=sim.read_text()
if raw:
    assert 'PASS 4096 raw partial sums' in text
    cycles=16
    scope='4x4 raw, K=16, continuous take, parallel partial outputs'
    activity='OpenSTA gate VCD seed 420, sixteen blocks, 256 cycles'
else:
    scope='4x4 scaled, K=16, one isolated tile incl. start and drain, external tensor finish'
    activity='OpenSTA gate VCD seed 419, eight tiles, 392 cycles'
    assert 'TESTS=1 PASS=1 FAIL=0' in text and 'nexus_fp4_top' in text
    cycles=int(re.search(r'case=2 blocks=1 cycles=(\d+) stalls=0',text)[1])
    assert cycles == 49
rate=16*16*1e9/(cycles*period)
power=rows.get('vcd_total_total',rows['total_total'])['value']
area=rows['design__die__area']['value']
for name,val,unit in [
    ('target_period',period,'ns'),('target_frequency',1000/period,'MHz'),
    ('cycles',cycles,'cycles'),('sustained_mac_rate',rate,'MAC/s'),
    ('operations',2*rate,'op/s'),('energy_per_mac',power/rate*1e12 if power else None,'pJ/MAC'),
    ('throughput_density',rate*1e6/area if area else None,'MAC/s/mm2'),
    ('efficiency',rate/power if power else None,'MAC/s/W')]:
    rows[name]=dict(value=val,unit=unit,source=f'{run}/resolved.json, {sim}, {run}/final/metrics.json, {rows.get("vcd_total_total",rows["total_total"])["source"]}')
report=dict(run=str(run),commit=Path('build',run.name+'.commit').read_text().strip(),
            flow_status='final views saved' if (run/f'final/gds/{top}.gds').is_file() else 'missing GDS',
            versions=Path('environment/TOOL_VERSIONS.md').read_text(),
            scope=scope,
            activity=(activity if 'vcd_total_total' in rows else 'vectorless') + ', nominal RC TT 25 C 1.80 V, 2 ops per MAC',
            config={k:cfg.get(k) for k in ['PDK','STD_CELL_LIBRARY','CLOCK_PERIOD','FP_CORE_UTIL','PL_TARGET_DENSITY_PCT','SYNTH_STRATEGY']},
            missing=[k for k,v in rows.items() if v['value'] is None],metrics=rows)
out=Path(sys.argv[3] if len(sys.argv)>3 else ('results/processed/raw_ppa' if raw else 'results/processed/baseline_ppa'))
out.parent.mkdir(exist_ok=True,parents=True)
out.with_suffix('.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
with out.with_suffix('.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['run','commit','metric','value','unit','source'])
    for name,row in rows.items():
        writer.writerow([run,report['commit'],name,*row.values()])
print('Missing:',report['missing'])
