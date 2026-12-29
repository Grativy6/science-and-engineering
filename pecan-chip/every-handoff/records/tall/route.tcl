set tech ../tech
read_lef $tech/sky130_fd_sc_hd.tlef
read_lef $tech/sky130_fd_sc_hd_merged.lef
read_liberty $tech/sky130_fd_sc_hd__tt_025C_1v80.lib
read_lef otp.lef
read_liberty otp.lib
read_verilog mapped.v
link_design tt_um_pecan_wafer
read_sdc clock.sdc
source outline.tcl
place_macro -macro_name row -location {2.76 2.72} -orientation R0 -exact
cut_rows -halo_width_x 2.76 -halo_width_y 2.72
source $tech/setRC.tcl
set_routing_layers -signal met1-met4 -clock met3-met4
set_global_routing_layer_adjustment met1-met4 0.2
set_dont_use [get_lib_cells {*/sky130_fd_sc_hd__lpflow_* */sky130_fd_sc_hd__probe*}]
add_global_connection -net VPWR -inst_pattern {.*} -pin_pattern {^VPWR$} -power
add_global_connection -net VGND -inst_pattern {.*} -pin_pattern {^VGND$} -ground
add_global_connection -net VPWR -inst_pattern {.*} -pin_pattern {^VPB$}
add_global_connection -net VGND -inst_pattern {.*} -pin_pattern {^VNB$}
global_connect
set_voltage_domain -name CORE -power VPWR -ground VGND
define_pdn_grid -name grid -voltage_domains CORE -pins met4
add_pdn_stripe -grid grid -layer met1 -width 0.48 -pitch 5.44 -offset 0 -followpins
add_pdn_stripe -grid grid -layer met4 -width 1.6 -pitch 38.87 -offset 16.32
add_pdn_connect -grid grid -layers {met1 met4}
pdngen
tapcell -halo_width_x 2.76 -halo_width_y 2.72 -distance 14 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1
repair_tie_fanout sky130_fd_sc_hd__conb_1/HI
repair_tie_fanout sky130_fd_sc_hd__conb_1/LO
global_connect
write_def floor.def
report_design_area
global_placement -routability_driven -density 0.55 -overflow 0.10
estimate_parasitics -placement
repair_design -slew_margin 10 -cap_margin 10
detailed_placement
check_placement
repair_clock_inverters
clock_tree_synthesis -buf_list {sky130_fd_sc_hd__clkbuf_2 sky130_fd_sc_hd__clkbuf_4 sky130_fd_sc_hd__clkbuf_8} -root_buf sky130_fd_sc_hd__clkbuf_4 -sink_clustering_enable -sink_clustering_size 20 -sink_clustering_max_diameter 65 -repair_clock_nets
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
repair_timing -setup
repair_timing -hold -hold_margin 0.16 -max_buffer_percent 20
detailed_placement
global_connect
check_placement
global_route -congestion_iterations 45 -congestion_report_file congestion.rpt -verbose
estimate_parasitics -global_routing
report_design_area
report_worst_slack -max
report_worst_slack -min
write_db grt.odb
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 4 -ratio_margin 35
global_connect
check_placement
# Remove only unconnected constant aliases in this newly generated in-memory block.
set block [ord::get_db_block]
foreach name {one_ zero_} {
    set net [$block findNet $name]
    if {$net ne "NULL"} {
        if {[llength [$net getITerms]] || [llength [$net getBTerms]] || [$net isSpecial]} {error "connected supply alias"}
        puts "EMPTY $name"
        odb::dbNet_destroy $net
    }
}
write_def placed.def
write_verilog -sort -remove_cells {sky130_fd_sc_hd__tapvpwrvgnd_1 sky130_fd_sc_hd__diode_2} physical.v
filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}
global_connect
check_placement
detailed_route -output_drc drc.rpt -output_guide_coverage coverage.csv -drc_report_iter_step 5 -verbose 1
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

report_checks -through [get_pins row/q] -path_delay max -format full_clock -digits 5
