source [file join [file dirname [info script]] common.tcl]
resume placed.odb
stamp clock
source clock_cells.tcl
set selected [get_cells $ck_buffers]
if {[llength $selected] != [llength $ck_buffers]} {error "synthesized clock buffer inventory"}
remove_buffers {*}$ck_buffers
repair_clock_inverters
clock_tree_synthesis -buf_list {CLKBUF_X3} -root_buf CLKBUF_X3 -sink_clustering_enable -sink_clustering_size 20 -sink_clustering_max_diameter 60 -repair_clock_nets
set_propagated_clock [all_clocks]
detailed_placement
estimate_parasitics -placement
sample after_cts
write_db tree2.odb
stamp balance
repair_timing -hold -hold_margin 0.065 -max_buffer_percent 15
detailed_placement
global_connect
check_placement
estimate_parasitics -placement
sample balanced
write_db ready.odb
stamp cts_done
