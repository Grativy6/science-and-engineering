source [file join [file dirname [info script]] common.tcl]
resume ready.odb
set_propagated_clock [all_clocks]
stamp routing
global_route -congestion_iterations 40 -congestion_report_file start.congestion -verbose
estimate_parasitics -global_routing
sample initial
stamp resize
global_route -start_incremental
repair_design -slew_margin 15 -cap_margin 20
detailed_placement
global_connect
check_placement
global_route -end_incremental -congestion_iterations 40 -congestion_report_file final.congestion -verbose
stamp grt_done
write_db grt.odb
estimate_parasitics -global_routing
sample final
report_checks -path_delay min -format full_clock -digits 5
report_checks -path_delay max -format full_clock -digits 5
stamp done
