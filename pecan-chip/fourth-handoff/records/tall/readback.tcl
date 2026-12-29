set tech ../tech
read_liberty $tech/sky130_fd_sc_hd__tt_025C_1v80.lib
read_liberty otp.lib
read_db routed.odb
read_sdc clock.sdc
source $tech/setRC.tcl
set_propagated_clock [all_clocks]
read_spef wires.spef
puts "CONNECTED [design_is_routed]"
check_placement
check_setup -verbose
report_parasitic_annotation -report_unannotated
report_check_types -max_slew -max_capacitance -violators
report_worst_slack -max -digits 5
report_worst_slack -min -digits 5
write_verilog -remove_cells {sky130_fd_sc_hd__fill_1 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__tapvpwrvgnd_1 sky130_fd_sc_hd__diode_2} final.v

report_checks -through [get_pins row/q] -path_delay max -format full_clock -digits 5
