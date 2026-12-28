set tech ../../tech
proc stamp {s} {puts "MILESTONE $s [clock seconds]"; flush stdout}
proc resume {file} {
    global tech
    read_liberty ../pin.lib
    read_db $file
    read_sdc clock.sdc
    source $tech/setRC.tcl
    set ::env(MAX_ROUTING_LAYER) metal10
    set ::env(MIN_CLK_ROUTING_LAYER) metal4
    set ::env(MIN_ROUTING_LAYER) metal2
    source $tech/fastroute.tcl
}
proc sample {label} {
    puts "MEASURE $label"
    report_design_area
    report_worst_slack -max -digits 6
    report_worst_slack -min -digits 6
    report_check_types -max_slew -max_capacitance -digits 6
}
