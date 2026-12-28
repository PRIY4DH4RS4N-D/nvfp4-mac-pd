"""Bundle two independently audited runs with local GDS, SPEF and review evidence."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from audit_run import audit


def files(report, expected):
    if audit(report):
        raise ValueError(f"Open physical violations in {report}")
    run = Path(json.loads(report.read_text())['run'])
    if json.loads((run/'resolved.json').read_text())['DESIGN_NAME'] != expected:
        raise ValueError(f"Unexpected design in {run}")
    final = run/'final'
    yield from [report, report.with_suffix('.csv'), run/'resolved.json',
                final/'gds'/f'{expected}.gds', final/'nl'/f'{expected}.nl.v',
                final/'spef/nom'/f'{expected}.nom.spef', final/'def'/f'{expected}.def',
                Path('results/figures')/(run.name+'.png')]
    yield from sorted((Path('results/signoff')/run.name).glob('*'))
    yield from sorted(run.glob('*-odb-reportdisconnectedpins/full_disconnected_pins_table.txt'))
    yield from sorted(run.glob('*-openroad-checkantennas*/reports/antenna_summary.rpt'))
    yield from sorted(run.glob('*-openroad-stapostpnr/*/checks.rpt'))
    yield from sorted((Path('build')).glob(run.name+'.eco'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('raw', type=Path)
    parser.add_argument('scaled', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    paths = [*files(args.raw,'fp4_mac_array'), *files(args.scaled,'nexus_fp4_top'),
             Path('docs/PROJECT_SPECIFICATION.md'), Path('constraints/baseline.sdc'),
             Path('environment/TOOL_VERSIONS.md'), *sorted(Path('results/verification').glob('*'))]
    checks = []
    for path in paths:
        checks.append(f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path}\n')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(args.output,'x',compression=ZIP_DEFLATED) as z:
        for path in paths:
            z.write(path)
        z.writestr('SHA256SUMS',''.join(checks))
    with ZipFile(args.output) as z:
        bad = z.testzip()
        if bad is not None:
            raise ValueError(bad)
    print(f'{args.output} contains {len(paths)} files plus SHA256SUMS')


if __name__ == '__main__':
    main()
