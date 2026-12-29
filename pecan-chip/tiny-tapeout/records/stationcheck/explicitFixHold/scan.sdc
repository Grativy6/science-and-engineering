create_clock -name core -period 100 [get_ports clk]
set in [get_ports {ui_in* uio_in* ena rst_n}]
set_input_delay -clock core -max 4.00 $in
set_input_delay -clock core -min 0.50 $in
set_output_delay -clock core -max 4.00 [all_outputs]
set_output_delay -clock core -min -0.1 [all_outputs]
set_input_transition 0.12 [all_inputs]
set_load 0.02 [all_outputs]
set_clock_uncertainty -setup 0.25 [get_clocks core]
set_clock_uncertainty -hold 0.05 [get_clocks core]
