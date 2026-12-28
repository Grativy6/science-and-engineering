# Repair an electrically overloaded driver from the last valid global guides and repeat detailed routing.
source [file join [file dirname [info script]] common.tcl]
resume original_guides.odb
stamp eco
source eco.tcl
set_propagated_clock [all_clocks]
set b [ord::get_db_block]
array set loc {}
foreach cell [$b getInsts] {
  set loc([$cell getName]) [list [$cell getLocation] [$cell getOrient]]
}
global_route -start_incremental
array set affected {}
foreach {name old new} $repairs {
    set inst [$b findInst $name]
    if {$inst eq "NULL" || [[$inst getMaster] getName] ne $old} {error "unexpected original $name"}
    replace_cell $name $new
    if {[[$inst getMaster] getName] ne $new} {error "replacement failed"}
    set affected($name) 1
    puts "ECO_DRIVER $name $old $new"
}
detailed_placement -incremental
check_placement
foreach cell [$b getInsts] {
    set name [$cell getName]
    if {$loc($name) ne [list [$cell getLocation] [$cell getOrient]]} {
        set affected($name) 1
        puts "ECO_MOVED $name"
    }
}
unset loc
array set rip {}
foreach k [array names affected] {
    foreach term [[$b findInst $k] getITerms] {
        set net [$term getNet]
        if {$net eq "NULL" || [$net isSpecial]} continue
        set rip([$net getName]) 1
    }
}
foreach k [lsort [array names rip]] {
    set net [$b findNet $k]
    puts "AFFECTED $k"
}
global_connect
global_route -end_incremental -congestion_iterations 40 -verbose
write_db patch.odb
stamp patched
# Constant aliases in unused internal signals can create empty supply names.
# Never detach a physical pin. True VDD/VSS and the two driven tie nets stay.
set block [ord::get_db_block]
foreach name {one_ zero_} {
    set net [$block findNet $name]
    if {$net ne "NULL"} {
        if {[llength [$net getITerms]] || [llength [$net getBTerms]] || [$net isSpecial]} {error "connected supply alias $name"}
        puts "EMPTY $name"
        odb::dbNet_destroy $net
    }
}
detailed_route -output_drc drc.rpt -drc_report_iter_step 5 -verbose 1
stamp dr_end
write_db dr.odb
puts "CONNECTED [design_is_routed]"
report_wire_length -detailed_route -summary
stamp dr_done
