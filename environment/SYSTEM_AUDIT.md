# Local audit · 2026-12-27 17:21 UTC

| Resource | Observation |
|---|---|
| OS | Ubuntu 22.04.5 LTS Jammy, Linux 6.8.0-40-generic, x86_64 |
| Execution | Native Linux appears likely. systemd-detect-virt returned none, kernel has no WSL marker. Managed filesystem restrictions apply. |
| CPU | Intel Core Ultra 5 125H, 1 socket, 14 distinct cores, 18 online logical processors, nproc 18, cpuset 0–17 |
| Memory | 15 GiB total, 9.6 GiB available, 3.7 GiB free, 2 GiB swap unused. Root cpu.max and memory.max absent. No guarantee of exclusive capacity. |
| Disk | /dev/nvme0n1p5 ext4 shared by workspace, / and /tmp. 49,365,041,152 bytes total, 14,738,391,040 used, 32,085,848,064 available to user. |
| Workspace | /home/pd/NEXUS-FP4 contained only protected .agents, .aws, .codex and empty read-only .git. Git found no repository or configured identity. Created project/ as the working tree. |
| Present | Git 2.34.1, Python 3.10.12, Tcl 8.6.12. venv import discoverable, ensurepip absent. |
| Absent on PATH | pip3, gcc, g++, make, cmake, docker, podman, nix, openlane, openroad, yosys, sta, verilator, iverilog, vvp, klayout, magic, netgen, volare, cocotb-config, pytest |
| Python module lookup absent | pip, numpy, cocotb, pytest, openlane, volare |
| PDK and caches | PDK_ROOT unset. No matches for SKY130, PDK, OpenLane or OpenROAD under home, /opt or /usr/local through depth 5. No ~/.volare, ~/.ciel, ~/.docker, /nix or /usr/local/share/pdk. ~/.cache 213 MiB. |

Recheck from the intended working directory with these read-only probes. Available memory includes reclaimable cache. Count distinct cores directly because SMT differs across cores.

```bash
pwd
ls -la
git status -sb
cat /etc/os-release
uname -srmo
systemd-detect-virt
lscpu
lscpu -p=CORE | grep -v '^#' | sort -u | wc -l
nproc
free -h
df -B1 . /tmp /
command -v openlane openroad yosys sta verilator iverilog
printenv PDK_ROOT
find /opt /usr/local "$HOME" -maxdepth 5 \( -iname '*sky130*' -o -iname '*pdk*' -o -iname 'openlane*' -o -iname 'openroad*' \) -print
```

Search scope excludes inaccessible paths and deeper installations. PATH presence alone cannot verify a flow.
