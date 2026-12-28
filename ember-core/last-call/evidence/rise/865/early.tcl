read_liberty cells.lib
read_verilog mapped.v
link_design capture
create_clock -name I -period 43.42194000 -waveform {0 21.71097000} [get_ports clk]
set_clock_transition 0.020 [all_clocks]
set_clock_uncertainty -setup 0.050 [all_clocks]
set_clock_uncertainty -hold 0.050 [all_clocks]
set_wire_load_model -name 5K_hvratio_1_1
set_case_analysis 1 [get_ports reset_n]
set ports [get_ports {issue eligible rights*}]
set_input_delay -clock I -max 0.200 $ports
set_input_delay -clock I -min 0.100 $ports
set_input_delay -clock I -clock_fall -fall -max 0.200 [get_ports current_veto]
set_input_delay -clock I -clock_fall -rise -max 20.71097000 [get_ports current_veto]
set_input_delay -clock I -clock_fall -min 0.100 [get_ports current_veto]
set_input_transition 0.030 $ports
set_input_transition 0.030 [get_ports current_veto]
set_load 5.0 [all_outputs]
set_output_delay -clock I -max 0.200 [all_outputs]
set_output_delay -clock I -min 0.000 [all_outputs]
puts CHECKS
check_setup -verbose -no_clock -unconstrained_endpoints -multiple_clock -loops
puts PATH
report_checks -rise_from [get_ports current_veto] -to [get_pins _173_/D] -path_delay max -format full_clock -digits 6 -no_line_splits
puts GENERAL
report_checks -path_delay max -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
report_checks -path_delay min -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
puts ELECTRICAL
report_check_types -max_transition -all_violators -digits 6
puts DONE
exit
