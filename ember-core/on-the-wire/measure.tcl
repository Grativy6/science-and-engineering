# Timing evidence for one physical design. Read a fresh database for each trial.
source [file join [file dirname [info script]] common.tcl]
proc survey {} {
    puts "CHECKS"
    check_setup -verbose -no_clock -unconstrained_endpoints -multiple_clock -loops
    puts "END_CHECKS"
    report_clock_properties
    report_units
    report_design_area
    set b [ord::get_db_block]
    set core [$b getCoreArea]
    set die [$b getDieArea]
    puts "GEOMETRY [$b getDbUnitsPerMicron] [$core xMin] [$core yMin] [$core xMax] [$core yMax] [$die xMax] [$die yMax]"
    puts "CELLS [llength [$b getInsts]]"
    foreach c [all_clocks] {
        puts "BANK [get_name $c] [llength [all_registers -rise_clock $c -cells]] [llength [all_registers -fall_clock $c -cells]]"
    }
    puts "GUARD"
    report_check_types -max_slew -max_capacitance -violators -digits 6 -no_line_splits
    puts "END_GUARD"
    foreach i {max min} {
        puts "TOTAL $i"
        report_worst_slack -$i -digits 6
        report_tns -$i -digits 6
        report_checks -path_delay $i -sort_by_slack -group_path_count 1 -format full_clock_expanded -digits 6 -fields {capacitance slew fanout net} -no_line_splits
        puts "END_TOTAL $i"
    }
    puts "CLOCK_PAIRS"
    foreach a [all_clocks] {
        foreach x {rise fall} {
            foreach b [all_clocks] {
                foreach y {rise fall} {
                    puts "PAIR [get_name $a] $x [get_name $b] $y"
                    report_checks -${x}_from $a -${y}_to $b -path_delay max -group_path_count 1 -format summary -digits 6 -no_line_splits
                }
            }
        }
    }
    puts "PAIR_END"
    flush stdout
}
