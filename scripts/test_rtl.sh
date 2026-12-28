#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH" PYTHONPATH="$PWD"
export PYGPI_PYTHON_BIN="$PWD/.venv/bin/python"
export LIBPYTHON_LOC=$(cocotb-config --libpython)
export MODULE=verification.testbench.test_mac TOPLEVEL=fp4_mac_baseline TOPLEVEL_LANG=verilog
files=(rtl/arithmetic/*.sv rtl/baseline/*.sv)
dir=build/mac
flags=()
export RANDOM_SEED=417
if [[ $# == 2 ]]; then
    export TOPLEVEL=nexus_fp4_top MODULE=${ARRAY_TEST:-verification.testbench.test_array} RANDOM_SEED=418
    files+=(rtl/array/*.sv)
    dir=build/array-$1-$2
    flags=(-P"$TOPLEVEL.M=$1" -P"$TOPLEVEL.N=$2")
fi
mkdir -p build
dir=$(mktemp -d "$dir.XXXXXXXX")
mkdir -p "$dir"
printf '%s\n' '`timescale 1ns/1ps' > "$dir/time.v"
echo "module dump; initial begin \$dumpfile(\"trace.vcd\"); \$dumpvars(0, $TOPLEVEL); end endmodule" >> "$dir/time.v"
iverilog -g2012 "${flags[@]}" -s dump -s "$TOPLEVEL" -o "$dir/sim" "$dir/time.v" "${files[@]}"
cd "$dir"
mkdir -p hostlibs
for lib in libexpat.so.1 libffi.so.8 libz.so.1 libbz2.so.1.0 liblzma.so.5 libcrypto.so.3; do
    ln -sfn "/usr/lib/$(uname -m)-linux-gnu/$lib" hostlibs/
done
LD_LIBRARY_PATH=$PWD/hostlibs vvp -M "$(cocotb-config --lib-dir)" -m libcocotbvpi_icarus sim
grep -q '<testcase ' results.xml && ! grep -Eq '<(failure|error)' results.xml
