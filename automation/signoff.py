"""Preserve compact reports and verify corner coverage for a finished run."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path


def archive(run):
    top = json.loads((run / 'resolved.json').read_text())['DESIGN_NAME']
    gds = run / 'final/gds' / (top + '.gds')
    metrics = run / 'final/metrics.json'
    data = json.loads(metrics.read_text())
    sta = next(run.glob('*-openroad-stapostpnr'))
    lvs = next(run.glob('*-netgen-lvs/reports/lvs.netgen.rpt'))
    out = Path('results/signoff') / run.name
    out.mkdir(parents=True, exist_ok=True)
    (out / 'layout.sha256').write_text(
        f'{hashlib.sha256(gds.read_bytes()).hexdigest()}  {gds}\n')
    for path in [sta/'summary.rpt', sta/'nom_tt_025C_1v80/power.rpt', metrics, lvs,
                 *Path('build').glob(run.name+'.power'), *Path('build').glob(run.name+'.sim')]:
        shutil.copyfile(path, out/path.name)
    checks = ['timing__setup__ws','timing__hold__ws','timing__setup__tns',
              'timing__hold__tns','timing__setup_vio__count','timing__hold_vio__count',
              'design__max_slew_violation__count','design__max_cap_violation__count',
              'design__max_fanout_violation__count','timing__unannotated_net_filtered__count']
    corners = sorted(p.name for p in sta.iterdir() if (p/'checks.rpt').is_file())
    if len(corners) != 9:
        raise ValueError(corners)
    with (out/'corners.csv').open('w') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['corner', *checks])
        for corner in corners:
            writer.writerow([corner, *(data[f'{key}__corner:{corner}'] for key in checks)])
    issues = {k:data[k] for k in checks[4:] + [
        'design__critical_disconnected_pin__count','antenna__violating__nets',
        'route__drc_errors','magic__drc_error__count','klayout__drc_error__count',
        'design__lvs_error__count','design__xor_difference__count',
        'design__power_grid_violation__count'] if data[k]}
    if 'Final result: Circuits match uniquely.' not in lvs.read_text():
        issues['unique_lvs_match'] = False
    print(run, 'exceptions', issues)
    return bool(issues)


if __name__ == '__main__':
    failures = [archive(Path(run)) for run in sys.argv[1:]]
    sys.exit(2 if any(failures) else 0)
