"""Check one saved SKY130 run against the archived evidence without editing it."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from check_boundary import verify


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(report_path):
    report=json.loads(report_path.read_text())
    run=Path(report['run'])
    archive=Path('results/signoff')/run.name
    cfg=json.loads((run/'resolved.json').read_text())
    top=cfg['DESIGN_NAME']
    gds=run/'final/gds'/f'{top}.gds'
    require('Flow complete.' in (run/'flow.log').read_text(),'flow did not finish')
    require(report['commit']==Path('build',run.name+'.commit').read_text().strip(),'revision mismatch')
    require(not report['missing'] and report['flow_status']=='final views saved','missing output')
    require(hashlib.sha256(gds.read_bytes()).hexdigest()==(archive/'layout.sha256').read_text().split()[0],'GDS mismatch')
    require('Final result: Circuits match uniquely.' in (archive/'lvs.netgen.rpt').read_text(),'LVS mismatch')
    require(cfg['PDK']=='sky130A' and cfg['STD_CELL_LIBRARY']=='sky130_fd_sc_hd','incorrect technology')
    verify(run)
    m={k:v['value'] for k,v in report['metrics'].items()}
    actual=json.loads((run/'final/metrics.json').read_text())
    require(actual==json.loads((archive/'metrics.json').read_text()),'archive drift')
    csvdata=list(csv.DictReader(report_path.with_suffix('.csv').read_text().splitlines()))
    require(len(csvdata)==len(m) and {row['metric'] for row in csvdata}==set(m),'CSV keys')
    for row in csvdata:
        key=row['metric']
        require(row['unit']==report['metrics'][key]['unit'] and float(row['value'])==m[key],key)
        if key in actual:
            require(m[key]==actual[key],key+' source mismatch')
    checks=list(csv.DictReader((archive/'corners.csv').read_text().splitlines()))
    expected={rc+'_'+pvt for rc in ['min','max','nom'] for pvt in ['tt_025C_1v80','ss_100C_1v60','ff_n40C_1v95']}
    require(len(checks)==9 and {x['corner'] for x in checks}==expected,'corner set')
    issues=[]
    for corner in checks:
        name=corner.pop('corner')
        for key,s in corner.items():
            val=float(s)
            require(math.isfinite(val) and val==actual[key+'__corner:'+name],name+' '+key)
            if val<0 or (key.endswith('count') and val):
                issues.append((name,key,val))
    for key in ('design__xor_difference__count','magic__drc_error__count',
                'klayout__drc_error__count','route__drc_errors','design__lvs_error__count',
                'design__power_grid_violation__count','antenna__violating__nets','antenna__violating__pins'):
        if actual[key]:
            issues.append((key,actual[key]))
    # Independent workload check based on the gate-level trace length.
    raw=top=='fp4_mac_array'
    phrase='PASS 4096 raw partial sums' if raw else 'PASS 128 gate results in 392 cycles'
    require(phrase in (archive/(run.name+'.sim')).read_text(),'unverified gate trace')
    require(m['annotated_pins']>0,'missing VCD')
    rate=(4096/256 if raw else 2048/392)*1e9/cfg['CLOCK_PERIOD']
    require(math.isclose(m['sustained_mac_rate'],rate),'rate mismatch')
    require(math.isclose(m['energy_per_mac'],m['vcd_total_total']/rate*1e12),'energy mismatch')
    print(run.name, 'GDS, unique LVS, pin set, 9 corners, CSV/JSON and energy checked')
    print('Reported violations:', issues)
    return bool(issues)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('reports',type=Path,nargs='+')
    failures=[audit(p) for p in parser.parse_args().reports]
    raise SystemExit(2 if any(failures) else 0)
