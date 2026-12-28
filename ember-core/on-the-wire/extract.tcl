source [file join [file dirname [info script]] measure.tcl]
resume dr.odb
stamp routed
set_propagated_clock [all_clocks]
puts "CONNECTED [design_is_routed]"
check_placement
write_def layout.def
write_verilog -sort physical_out.v
stamp extract
define_process_corner -ext_model_index 0 X
set_extraction_rules_file $tech/rcx_patterns.rules
extract_parasitics
write_spef wires.spef
stamp readback
read_spef wires.spef
report_parasitic_annotation
survey
stamp measured
