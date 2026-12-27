create_clock -name clk -period 40 [get_ports clk]
set_clock_uncertainty 0.25 [get_clocks clk]
set_clock_transition 0.15 [get_clocks clk]
set data_inputs [all_inputs -no_clock]
set_input_delay -clock clk -max 8 $data_inputs
set_input_delay -clock clk -min 0.5 $data_inputs
set_output_delay -clock clk -max 8 [all_outputs]
set_output_delay -clock clk -min -0.1 [all_outputs]
set_input_transition 0.15 $data_inputs
set_load 0.02 [all_outputs]
