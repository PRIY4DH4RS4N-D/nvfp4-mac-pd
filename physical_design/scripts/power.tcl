# Invoke via sta -no_init -exit, with NETLIST, PDK_ROOT, SPEF and TRACE.
read_liberty $::env(PDK_ROOT)/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog $::env(NETLIST)
link_design nexus_fp4_top
read_sdc constraints/baseline.sdc
if {[info exists ::env(SPEF)]} {
    read_spef $::env(SPEF)
    set_propagated_clock [all_clocks]
}
read_vcd -scope activity/dut $::env(TRACE)
report_power -digits 8
