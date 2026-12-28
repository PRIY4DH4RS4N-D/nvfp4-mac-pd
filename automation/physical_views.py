"""Draw physical views from DEF coordinates, in micrometres. No generated geometry."""
import json
import re
import sys
from pathlib import Path

run=Path(sys.argv[1])
out=Path('results/figures')
out.mkdir(parents=True,exist_ok=True)
cfg=json.loads((run/'resolved.json').read_text())
sizes={}
for path in cfg['CELL_LEFS']:
    sizes.update({name:(w,h) for name,w,h in re.findall(
        r'^MACRO (\S+).*?\bSIZE ([\d.]+) BY ([\d.]+)',Path(path).read_text(),re.M|re.S)})


def stage(step):
    return next(run.glob('*-openroad-'+step+'/*.def')).read_text()


def write(name,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">'
    svg+=f'<rect width="100%" height="100%" fill="#0b1d30"/><g transform="translate(0 {h}) scale(1 -1)">'
    (out/(name+'.svg')).write_text(svg+''.join(body)+'</g></svg>\n')


pdn=stage('generatepdn')
units=int(re.search(r'MICRONS (\d+)',pdn)[1])
w,h=[int(x)/units for x in re.search(r'DIEAREA .*?\( (\d+) (\d+) \) ;',pdn).groups()]
grid=[]
for layer,width,x,y,a,b in re.findall(r'(met\d) (\d+) \+ SHAPE (?:STRIPE|FOLLOWPIN) \( (\d+) (\d+) \) \( (\d+) (\d+) \)',pdn):
    color={'met1':'#285274','met3':'#407e94','met2':'#375477','met4':'#49b7ca','met5':'#ffbc60'}[layer]
    grid.append(f'<path d="M{int(x)/units} {int(y)/units}L{int(a)/units} {int(b)/units}" stroke="{color}" stroke-width="{int(width)/units}"/>')
assert grid
write('floorplan_pdn',grid)


def cells(text):
    for name,typ,x,y in re.findall(r'^    - (\S+) (\S+) .*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \)',text,re.M):
        if typ in sizes:
            yield name,typ,int(x)/units,int(y)/units


placed=[]
for name,typ,x,y in cells(stage('detailedplacement')):
    dx,dy=sizes[typ]
    color='#fbc268' if '__df' in typ else '#41b4c0' if 'tapvpwr' not in typ else '#566786'
    placed.append(f'<rect x="{x}" y="{y}" width="{dx}" height="{dy}" fill="{color}" stroke="#0b1d30" stroke-width=".18"/>')
assert placed
write('placement',placed)
cts=stage('cts')
locations={n:(x,y) for n,t,x,y in cells(cts)}
edges=[]
for net in re.findall(r' - clknet_.*?;',cts,re.S):
    items=re.findall(r'\( (\S+) (\S+) \)',net)
    driver=next((n for n,p in items if p=='X'),None)
    if driver not in locations:
        continue
    x,y=locations[driver]
    for n,p in items:
        if n not in locations or n==driver:
            continue
        a,b=locations[n]
        color='#ffbc60' if n.startswith('clkbuf') else '#49b7ca'
        edges.append(f'<path d="M{x} {y}L{a} {b}" stroke="{color}" stroke-width=".5"/>')
assert edges
write('clock_tree',edges)
print('PDN segments, placed footprints, CTS connections',len(grid),len(placed),len(edges))
