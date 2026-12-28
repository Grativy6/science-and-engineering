# One matched mapped netlist per working directory. Distances are microns.
set tech ../../tech
proc stamp {s} {puts "MILESTONE $s [clock seconds]"; flush stdout}
proc wires {} {
    global tech
    source $tech/setRC.tcl
    set ::env(MAX_ROUTING_LAYER) metal10
    set ::env(MIN_CLK_ROUTING_LAYER) metal4
    set ::env(MIN_ROUTING_LAYER) metal2
    source $tech/fastroute.tcl
}
proc power {} {
    add_global_connection -net VDD -inst_pattern {.*} -pin_pattern {^VDD$} -power
    add_global_connection -net VSS -inst_pattern {.*} -pin_pattern {^VSS$} -ground
    global_connect
}
stamp load
read_lef $tech/NangateOpenCellLibrary.tech.lef
read_lef $tech/NangateOpenCellLibrary.macro.mod.lef
read_liberty ../pin.lib
read_verilog physical.v
link_design first_light
read_sdc clock.sdc
set block [ord::get_db_block]
puts "LINKED [llength [$block getInsts]]"
report_design_area
stamp floor
initialize_floorplan -utilization 35 -aspect_ratio 1 -core_space 8 -site FreePDK45_38x28_10R_NP_162NW_34O
source $tech/make_tracks.tcl
wires
place_pins -hor_layers metal5 -ver_layers metal6
power
source $tech/grid_strategy-M1-M4-M7.tcl
pdngen
write_db floor.odb
stamp floor_done
stamp gpl
global_placement -density 0.50 -overflow 0.16 -initial_place_max_iter 5
write_db gpl.odb
stamp repair
estimate_parasitics -placement
repair_design -slew_margin 12 -cap_margin 12
detailed_placement
check_placement
write_db placed.odb
report_design_area
stamp place_done
