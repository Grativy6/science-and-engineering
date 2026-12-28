source [file join [file dirname [info script]] common.tcl]
resume grt.odb
set_propagated_clock [all_clocks]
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
stamp dr
detailed_route -output_drc drc.rpt -output_guide_coverage coverage.csv -drc_report_iter_step 5 -verbose 1
stamp dr_end
write_db dr.odb
puts "CONNECTED [design_is_routed]"
report_wire_length -detailed_route -summary
stamp dr_done
