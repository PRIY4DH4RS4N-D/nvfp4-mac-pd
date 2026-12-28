"""Produce a local HTML summary from a scaled run, with no remote assets."""
import json
import re
import html
import sys
from pathlib import Path

out=Path('results')
stem=sys.argv[1] if len(sys.argv)>1 else 'baseline_ppa'
info=json.loads((out/'processed'/(stem+'.json')).read_text())
run=Path(info['run'])
metrics={k:r['value'] for k,r in info['metrics'].items()}
sta=next(run.glob('*-openroad-stapostpnr'))
power=Path('build',run.name+'.power').read_text()
cells=next(run.glob('*-openroad-fillinsertion/openroad-fillinsertion.log')).read_text()
grt=Path(info['metrics']['routing_usage']['source']).read_text()
parent=Path('build',run.name+'.parent')
base=Path(parent.read_text().strip()) if parent.exists() else run
layout=run.name+'.png' if parent.exists() else 'scaled_klayout.png'
syn=json.loads(next(base.glob('*-yosys-synthesis/reports/stat.json')).read_text())
mapped=syn['modules']['\\nexus_fp4_top']['num_cells_by_type']
stages=['K-axis input','16 parallel MACs','Shared scaler','16 signed sums','Host FP32 finish']
def bars(title,data,unit):
    ceiling=max(data.values())
    assert ceiling>0
    items=''
    for label,v in data.items():
        items+=f'<div class="row"><span>{html.escape(label)}</span><div><b style="width:{v*100/ceiling}%"></b></div><code>{v:,.4g} {unit}</code></div>'
    return f'<section><h2>{title}</h2>{items}</section>'

corners=sorted(sta.glob('*/ws.max.rpt'))
def slacks(kind):
    return {c.parent.name:float((c.parent/f'ws.{kind}.rpt').read_text().split()[-1]) for c in corners}

areas={k:float(v) for k,v in re.findall(r'^  ([A-Za-z -]+?) +\d+ +([.\d]+) *$',cells.split('Cell type report:')[-1],re.M) if k not in ('Total','Fill cell')}
layers={k:float(v) for k,v in re.findall(r'^(met\d)\s+\d+\s+\d+\s+([.\d]+)%',grt,re.M)}
power_groups={k:float(v)*1000 for k,v in re.findall(r'^(Clock|Sequential|Combinational)\s+\S+\s+\S+\s+\S+\s+(\S+)',power,re.M)}
assert len(corners)==9 and len(layers)==5 and len(power_groups)==3
parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXUS-FP4 · Routed baseline</title>
<style>
body{background:#eef3f6;color:#102c3c;font:16px/1.5 system-ui;margin:auto;padding:4vw;max-width:1240px}
header{padding:28px;background:#0c263d;color:white;border-top:5px solid #17c2a9}
h1{font-size:clamp(26px,4vw,50px);letter-spacing:-.04em;margin:.2em 0}
h2{font-size:18px;margin:.3em 0 1em}
main,.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(460px,100%),1fr));gap:16px;margin:16px 0}
section,figure{padding:1.5em;background:white;margin:0}
figcaption{margin-top:8px;font-size:14px}
img{width:100%;aspect-ratio:1;object-fit:contain;background:#0b1d30}
.row{display:grid;grid-template-columns:39% 40% 21%;align-items:center;font-size:13px;margin:8px 0}
.row div{background:#eef3f6;height:10px}b{display:block;background:#008b81;height:100%}
code{text-align:right}summary{cursor:pointer}small{overflow-wrap:anywhere}
.warning{padding:16px;background:#fff0d4;border-left:5px solid #bc6900}
</style><header><small>SKY130A &nbsp; / &nbsp; 4 × 4 &nbsp; / &nbsp; POST-ROUTE</small>
<h1>NEXUS-FP4 scaled baseline</h1>''',
f'''<small>{run.name} · {info["commit"][:10]} · 40 ns clock · 49 cycles per K=16 tile</small></header>
<p class="warning">Physical checks &nbsp; • &nbsp; {metrics['antenna__violating__nets']} antenna nets, {metrics['design__max_slew_violation__count']} slew and {metrics['design__max_cap_violation__count']} capacitance violations. See the run reports for all checks and reserved sign pins.</p>
<section><h2>Conceptual data path</h2>{' &nbsp; → &nbsp; '.join(stages)}</section><main>''']
for image,caption in [('floorplan_pdn.svg','Power grid · DEF supply stripes and standard-cell rails'),('placement.svg','Legalized DEF cell footprints · registers in gold'),('clock_tree.svg','CTS connectivity · straight links between cell origins, before routing'),(layout,'KLayout · final GDSII, 507.825 × 518.545 µm')]:
    parts.append(f'<figure><a href="figures/{image}"><img src="figures/{image}" alt="{caption}"></a><figcaption>{caption}</figcaption></figure>')
parts.extend([bars('Setup slack by corner',slacks('max'),'ns'),bars('Hold slack by corner',slacks('min'),'ns'),
              bars('Global routing demand / capacity',layers,'%'),
              bars('VCD power by group · TT 25 °C, 1.80 V',power_groups,'mW'),
              bars('Standard-cell area excluding fill',areas,'µm²'),
              bars('Flat Yosys netlist · ten most common cells',
                   {k.split('__')[-1]:v for k,v in sorted(mapped.items(),key=lambda x:-x[1])[:10]},'cells'),
              '</main><section><h2>Evidence and units</h2>Bars scale to each panel maximum. The power trace covers 392 cycles of zero-delay gate simulation. Global layer demand is an average, not peak local congestion. Click each layout for its full view. <a href="processed/baseline_ppa.csv">CSV</a> · <a href="processed/baseline_ppa.json">JSON</a></section></html>'])
target='scaled_baseline' if stem=='baseline_ppa' else stem
(out/(target+'.html')).write_text('\n'.join(parts).replace('processed/baseline_ppa.',f'processed/{stem}.'))
