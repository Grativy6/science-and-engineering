source [file join [file dirname [info script]] common.tcl]
resume grt.odb
set_propagated_clock [all_clocks]
stamp strengthen
source changes.tcl
global_route -start_incremental
foreach {inst old new} $repairs {
    set obj [[ord::get_db_block] findInst $inst]
    if {$obj eq "NULL" || [[$obj getMaster] getName] ne $old} {error "unexpected driver $inst"}
    replace_cell $inst $new
    if {[[$obj getMaster] getName] ne $new} {error "failed replacement $inst"}
    puts "RESIZED $inst $old $new"
}
detailed_placement -incremental
global_connect
check_placement
global_route -end_incremental -congestion_iterations 40 -congestion_report_file strength.congestion -verbose
stamp grt_done
write_db strong.odb
estimate_parasitics -global_routing
sample final
stamp done
