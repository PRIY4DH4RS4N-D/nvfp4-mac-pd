# Phase 1 inventory · 2026-12-27

| Component | Observation | Intended provenance |
|---|---|---|
| Git | 2.34.1 | Ubuntu host |
| Python | 3.10.12, project venv and pip verified | Host with matching venv support |
| Tcl | 8.6.12 | Host, recheck inside shell |
| GCC, G++, Make | GCC 13.2.0, G++ present, Make 4.4.1 | Nix build inputs |
| Nix | 2.36.1 (Determinate 3.26.0) | OpenLane Linux installation guide |
| OpenLane | v2.3.10 | 2.3.10 at b89f7866fd3d19da470220baf89d0e7804962941 |
| Yosys, OpenROAD, OpenSTA | 0.46 (e97731b9), edf00dff99f6c40d67a30c0e22a8191c5d2ed9d6, 2.6.0 | OpenLane distribution |
| Verilator, Icarus, vvp | 5.018, 12.0, simulation passed | OpenLane distribution |
| Magic, Netgen, KLayout | executables present, versions pending | OpenLane distribution |
| SKY130A, sky130_fd_sc_hd | verified Volare link and HD views | Required open_pdks 0fe599b2afb6708d281543108caf8310912f54af from openlane/open_pdks_rev |
| Cocotb, NumPy, pytest | 1.9.2, 1.26.4, 8.3.5 imported | Direct pins in requirements.txt |

Recheck in the actual run shell. Capture executable paths, Git HEAD, Nix version and store paths, OpenLane version, Volare active revision and resolved PDK path, simulator versions, tool banners from run logs, and the verification venv pip freeze. No proposed pin counts as an observed installation.
