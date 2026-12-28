# Scaled route experiments

The original run and each subsequent route are preserved under separate IDs. [Original evidence](SCALED_BASELINE.md) includes the actual mapping, global placement and CTS. These follow-up trials reuse that physical checkpoint. They leave RTL, clock, input and output budgets, and die size unchanged.

| Run suffix in runs/ | Change | Post-route result |
|---|---|---|
| scaled_20261227T182614Z | Initial OpenLane default design repair | Three antenna nets. Peak slow corner had 436 slew and 14 capacitance checks failing. |
| repair_20261228T000548Z | Invalid quoted corner list passed to the CLI | Rejected as a research result. The resizer read TT and reproduced the three antenna failures. |
| repair_20261228T000704Z | Select a single slow corner, 40% slew and load margins, 50% antenna margin | 30 buffers and 12 resized cells. Two met1 side-area violations at 401.06 and 401.28 vs 400. One slew and one capacitance violation on _08963_/Y. |
| repair_20261228T001248Z | 55% slew and load margins, 75% antenna margin | 104 buffers inserted and 60 cells resized. Timing and electrical checks passed at all nine corners. One met1 side-area ratio 427.75 at _10515_/A on _04615_. |
| baselineeco_20261228T001734Z | Legalize a diode next to _10515_/A and reroute | Original net cleared. A different branch on net1504 at _11062_/B2 reached 473.22. |
| baselineeco_20261228T002114Z | Start again at the guard-margin checkpoint, place diodes at both sinks and reroute | No antenna, detailed-route, timing or electrical violations in the post-route reports. |

Global routing estimates capacitance using approximate paths. Actual detours, wire layers and diode capacitance alter final loads. A clean estimate cannot replace extraction. An antenna diode supplies a discharge path during fabrication. Legalization can move nearby standard cells and change the routes of nets that passed on the last attempt. The second diode is specific to the observed receiver. Never reuse an instance name without checking the corresponding net in the new database.

## Reproduce the selected path

Set BASE to the output directory of `physical_design/scripts/run.sh scaled`. The commands below use example paths from this workspace. For a rerun substitute the new timestamped IDs. Review the detailed-route antenna reports and pin names again after each stage. To reproduce the intermediate one-diode trial, use only the first pin.

```bash
BASE=runs/scaled_20261227T182614Z
physical_design/scripts/repair.sh "$BASE" guard
GUARD=runs/repair_20261228T001248Z
physical_design/scripts/diode.sh "$GUARD" _10515_/A _11062_/B2
FINAL=runs/baselineeco_20261228T002114Z
scripts/review_scaled.sh "$FINAL" build/test4.log
.venv/bin/python automation/audit_run.py "results/processed/$(basename "$FINAL").json"
```

The general validator reports exit 2 on any disconnected port. In this design, confirm the eight sign inputs by running the independent audit. It checks the actual disconnected pin table, the macro antenna-model report, zero critical disconnections, GDS checksum, netlist match, nine corner reports, physical counts, gate trace and arithmetic consistency. Any unexpected disconnected pin or real antenna ratio failure blocks acceptance. No timing path exceptions are used.

The final two-receiver run passed independent GDS readback, LVS, both DRC decks, timing, electrical and antenna checks. After reviewing the eight reserved input pins, select a validated run using `python3 automation/select_scaled.py results/processed/baselineeco_20261228T002114Z.json` and regenerate the dashboard with `python3 automation/scaled_dashboard.py`. The first run remains available as [scaled_initial.html](../../results/scaled_initial.html). See [final PPA](BASELINE_REPORT.md).
