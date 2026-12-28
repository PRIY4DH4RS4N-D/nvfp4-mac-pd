"""Read OpenLane 2.3.10 aggregate metrics and one explicit STA corner."""
import json
import re
from pathlib import Path

FIELDS = {
    "design__die__area":"um2", "design__core__area":"um2",
    "design__instance__area__stdcell":"um2", "design__instance__utilization":"ratio",
    "design__instance__count__stdcell":"count", "route__wirelength":"um",
    "route__vias":"count", "route__drc_errors":"count",
    "magic__drc_error__count":"count", "klayout__drc_error__count":"count",
    "design__lvs_error__count":"count","antenna__violating__nets":"count",
    "design__disconnected_pin__count":"count", "design__power_grid_violation__count":"count",
    "design__max_slew_violation__count":"count", "design__max_cap_violation__count":"count",
    "design__max_fanout_violation__count":"count",
}
for check in ('setup','hold'):
    for stat in ('ws','tns','vio__count'):
        FIELDS[f'timing__{check}__{stat}']='count' if stat.endswith('count') else 'ns'


def parse(run):
    top=json.loads((run/'resolved.json').read_text())['DESIGN_NAME']
    src=run/'final/metrics.json'
    data=json.loads(src.read_text())
    rows={}
    def add(name,value,unit,path):
        rows[name]=dict(value=value,unit=unit,source=str(path))
    for name,unit in FIELDS.items():
        name=name.replace('__vio__','_vio__')
        add(name,data.get(name),unit,src)
    for name,value in data.items():
        if name.startswith('design__instance__count__class:'):
            add(name,value,'count',src)
    parent=Path('build',run.name+'.parent')
    base=Path(parent.read_text().strip()) if parent.exists() else run
    syn=next(base.glob('*-yosys-synthesis/reports/stat.json'))
    design=json.loads(syn.read_text())['modules']['\\'+top]
    add('synthesis_area',design.get('area'),'um2',syn)
    add('synthesis_cells',design.get('num_cells'),'count',syn)
    sta=next(run.glob('*-openroad-stapostpnr'))
    tt=sta/'nom_tt_025C_1v80'
    power=tt/'power.rpt'
    for group in ('Total','Clock'):
        line=next((s.split() for s in power.read_text().splitlines() if s.startswith(group+' ')),[])
        for i,key in enumerate(['internal','switching','leakage','total'],1):
            add(group.lower()+'_'+key,float(line[i]) if line else None,'W',power)
    clock=tt/'clock.rpt'
    text=clock.read_text()
    latency=re.search(r'([.\d]+)\s+([.\d]+) latency\s+([.\d]+) skew',text)
    for i,name in enumerate(('min_latency','max_latency','skew'),1):
        add(name,float(latency[i]) if latency else None,'ns',clock)
    grt=next(run.glob('*-openroad-repairdesignpostgrt/openroad-repairdesignpostgrt.log'),None)
    if Path('build',run.name+'.eco').exists():
        grt=next(run.glob('*-openroad-repairantennas/1-diodeinsertion/diodeinsertion.log'))
    if grt is None:
        grt=next(base.glob('*-openroad-globalrouting/openroad-globalrouting.log'))
    totals=re.findall(r'^Total\s+\d+\s+\d+\s+([.\d]+)%\s+\d+\s*/\s*\d+\s*/\s*(\d+)',grt.read_text(),re.M)
    for i,(name,u) in enumerate([('routing_usage','%'),('routing_overflow','tracks')]):
        add(name,float(totals[-1][i]) if totals else None,u,grt)
    activity=Path('build',run.name+'.power')
    sim=activity.with_suffix('.sim')
    passed = ('PASS 4096 raw partial sums' if top=='fp4_mac_array'
              else 'PASS 128 gate results in 392 cycles')
    if activity.exists() and passed in sim.read_text():
        text=activity.read_text()
        count=re.search(r'Annotated (\d+) pin activities',text)
        add('annotated_pins',int(count[1]) if count else None,'pins',activity)
        for group in ('Clock','Total'):
            line=next((s.split() for s in text.splitlines() if s.startswith(group+' ')),[])
            for i,key in enumerate(['internal','switching','leakage','total'],1):
                add('vcd_'+group.lower()+'_'+key,float(line[i]) if line else None,'W',activity)
    add('design__critical_disconnected_pin__count',data.get('design__critical_disconnected_pin__count'),'count',src)
    add('antenna__violating__pins',data.get('antenna__violating__pins'),'count',src)
    return rows
