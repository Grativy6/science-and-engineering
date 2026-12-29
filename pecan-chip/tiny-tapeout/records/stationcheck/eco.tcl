set tech ../tech
read_liberty $tech/sky130_fd_sc_hd__tt_025C_1v80.lib
read_db ../explicitFixHold/routed.odb
read_sdc clock.sdc
source $tech/setRC.tcl
set_routing_layers -signal met1-met4 -clock met3-met4
set_global_routing_layer_adjustment met1-met4 0.2
set_propagated_clock [all_clocks]
remove_fillers
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 1 -ratio_margin 5 -diode_only
report_design_area
global_connect
check_placement
write_def placed.def
write_verilog -sort -remove_cells {sky130_fd_sc_hd__tapvpwrvgnd_1 sky130_fd_sc_hd__diode_2} physical.v
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
global_connect
check_placement
detailed_route -output_drc drc.rpt -output_guide_coverage coverage.csv -drc_report_iter_step 4 -droute_end_iter 30 -verbose 1
puts "CONNECTED [design_is_routed]"
report_wire_length -detailed_route -summary
check_antennas -report_file antennas.rpt
check_power_grid -net VPWR -error_file power.rpt
check_power_grid -net VGND -error_file ground.rpt
write_def layout.def
write_db routed.odb
define_process_corner -ext_model_index 0 X
set_extraction_rules_file $tech/resolved.rules
extract_parasitics
write_spef wires.spef
read_spef wires.spef
report_parasitic_annotation
report_design_area
report_worst_slack -max -digits 5
report_worst_slack -min -digits 5
report_checks -path_delay max -format full_clock -digits 5
report_checks -path_delay min -format full_clock -digits 5
report_check_types -max_slew -max_capacitance -violators
check_setup -verbose
