"""Offline Phase 0 checks. Run from the repository root with Python 3."""
import re
from pathlib import Path


def check(label, condition):
    if not condition:
        raise SystemExit(f"FAIL {label}")
    print(f"PASS {label}")


docs = Path("docs")
required = [
    docs / f"{name}.md"
    for name in ("PROJECT_ROADMAP", "PROJECT_SPECIFICATION", "RESEARCH_REFERENCES",
                 "ENGINEERING_DECISIONS", "PROGRESS", "KNOWN_LIMITATIONS")
] + [Path("environment") / f"{name}.md" for name in ("SYSTEM_AUDIT", "STORAGE_BUDGET")]
check("tracking files", all(p.is_file() and p.stat().st_size for p in required))
for page in [Path("README.md"), *required]:
    links = re.findall(r'\]\(([^)]+)\)', page.read_text())
    check(str(page), all((page.parent / link).is_file()
                         for link in links if not link.startswith("https://")))
phases = re.findall(r"^\| (\d+) \|", (docs / "PROJECT_ROADMAP.md").read_text(), re.M)
check("ordered roadmap", phases == list(map(str, range(12))))
scale = 448 * 512
check("unsigned scale", scale.bit_length() == 18)
for name, peak, width in [
    ("decode", 12, 5), ("product", 12**2, 9), ("raw block", 16*144, 13),
    ("uniform sum", 4096*144, 21), ("scaled block", 2304*scale**2, 48),
    ("scaled tile entry", 4096*144*scale**2, 56),
]:
    check(f"{name} +/-{peak} in {width} signed bits",
          2**(width-2) <= peak < 2**(width-1))
