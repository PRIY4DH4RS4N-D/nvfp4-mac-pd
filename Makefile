.PHONY: check dirs
check:
	python3 scripts/check_foundation.py

dirs:
	mkdir -p $(addprefix rtl/,common arithmetic baseline optimized array) \
	  $(addprefix verification/,golden testbench vectors tests) constraints synthesis \
	  $(addprefix physical_design/,configs scripts reports) automation benchmarks \
	  $(addprefix results/,raw processed figures) layouts dashboard scripts environment \
	  $(addprefix docs/,research architecture mathematics verification physical_design decisions progress)
