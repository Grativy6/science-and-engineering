read_liberty ../cells.lib
read_verilog margin.v
link_design first_light
create_clock -name I -period 400.000000 -waveform {0.0 200.000000} [get_ports clk]
create_clock -name E -period 400.000000 -waveform {50.000000 250.000000} [get_ports eighth]
create_clock -name Q -period 400.000000 -waveform {100.000000 300.000000} [get_ports quad]
create_clock -name T -period 400.000000 -waveform {150.000000 350.000000} [get_ports third]
set_clock_transition 0.020 [all_clocks]
set_wire_load_model -name 5K_hvratio_1_1

# Ideal clocks. External synchronous fixture, timing in ns, capacitance in fF.
set ports {}
foreach p [all_inputs] {
    if {[get_name $p] ni {clk eighth quad third}} {lappend ports $p}
}
set_input_transition 0.030 $ports
set_input_delay -clock I -max 0.200 $ports
set_input_delay -clock I -min 0.100 $ports
set_case_analysis 1 [get_ports reset_n]
set_load 5.0 [all_outputs]
set_output_delay -clock I -max 0.200 [all_outputs]
set_output_delay -clock I -min 0.000 [all_outputs]
set_clock_uncertainty -setup 0.050 [all_clocks]
set_clock_uncertainty -hold 0.050 [all_clocks]
report_clock_properties
foreach c [all_clocks] {
    puts "BANK [get_name $c] [llength [all_registers -rise_clock $c -cells]] [llength [all_registers -fall_clock $c -cells]]"
}
puts "CELLS [llength [get_cells *]]"

puts "BEGIN CHECK"
check_setup -verbose -no_clock -unconstrained_endpoints -multiple_clock -loops
puts "END CHECK"

foreach a {I E Q T} { foreach x {rise fall} {
 foreach b {I E Q T} { foreach y {rise fall} {
    puts "PAIR $a $x $b $y"
    report_checks -${x}_from [get_clocks $a] -${y}_to [get_clocks $b] -path_delay max -group_count 1 -format summary -digits 6 -no_line_splits
 } }
}}
puts "PAIR_END"

foreach side {max min} {
    puts "TOTAL $side"
    report_checks -path_delay $side -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
}
puts "TOTAL_END"

puts "START_DETAIL"
report_checks -path_delay max -sort_by_slack -group_count 1 -format full_clock -fields {slew capacitance} -digits 6 -no_line_splits
puts "HOLD_DETAIL"
report_checks -path_delay min -sort_by_slack -group_count 1 -format full_clock -fields {slew capacitance} -digits 6 -no_line_splits
puts "END_DETAIL"
report_check_types -max_delay -min_delay -max_transition -min_pulse_width -min_period -recovery -removal -digits 6
puts "SLEW_START"
report_check_types -max_transition -all_violators -digits 6
puts "SLEW_STOP"

puts "STA_OK"
exit
