"""Confirm every disconnected port is a documented sign bit, never an internal load."""
import json
import re
import sys
from pathlib import Path


def verify(run):
    top=json.loads((run/'resolved.json').read_text())['DESIGN_NAME']
    expected={f'{port}[{bit}]' for port in ('sa','sb') for bit in (7,15,23,31)} if top=='nexus_fp4_top' else set()
    assert top in ('nexus_fp4_top','fp4_mac_array')
    details=next(run.glob('*-odb-reportdisconnectedpins'))/'full_disconnected_pins_table.txt'
    metrics=json.loads((run/'final/metrics.json').read_text())
    actual=set()
    if not details.exists():
        log=next(details.parent.glob('*.log'))
        if expected or 'Found 0 disconnected pin(s), of which 0 are critical.' not in log.read_text():
            raise ValueError(f'No disconnection evidence in {log}')
    for line in (details.read_text().splitlines() if details.exists() else []):
        if line.startswith('│'):
            fields=[x.strip() for x in line.split('│')[1:-1]]
            if len(fields)!=5 or fields[2]:
                raise ValueError(line)
            if fields[4]:
                actual.add(fields[4])
    if (actual!=expected or len(actual)!=metrics['design__disconnected_pin__count']
            or metrics['design__critical_disconnected_pin__count']):
        raise ValueError((actual,expected))
    if expected:
        pin_report=next(run.glob('*-odb-checkdesignantennaproperties/report.yaml'))
        signals=set(re.findall(r'^  - (\S+)$',pin_report.read_text(),re.M))
        if signals!=expected:
            raise ValueError((signals,expected))
    print(run, 'verified boundary, reserved inputs:', sorted(actual))


if __name__=='__main__':
    for arg in sys.argv[1:]:
        verify(Path(arg))
