# Phase 1 inventory · 2026-12-27

| Component | Observation | Intended provenance |
|---|---|---|
| Git | 2.34.1 | Ubuntu host |
| Python | 3.10.12, no ensurepip or pip | Host with matching venv support |
| Tcl | 8.6.12 | Host, recheck inside shell |
| GCC, G++, Make | missing | Check Nix shell first |
| Nix | absent | OpenLane Linux installation guide |
| OpenLane | absent | Target 2.3.10, exact Git SHA pending |
| Yosys, OpenROAD, OpenSTA | missing | OpenLane distribution |
| Verilator, Icarus, vvp | missing | Verify coverage in selected shell |
| Magic, Netgen, KLayout | missing | OpenLane distribution |
| SKY130A, sky130_fd_sc_hd | absent | Required open_pdks SHA pending |
| Cocotb, NumPy, pytest | absent | Proposed direct pins in requirements.txt |

Recheck in the actual run shell. Capture executable paths, Git HEAD, Nix version and store paths, OpenLane version, Volare active revision and resolved PDK path, simulator versions, tool banners from run logs, and the verification venv pip freeze. No proposed pin counts as an observed installation.
