# A fresh DEF import and a fresh clock definition for each challenge.
source [file join [file dirname [info script]] measure.tcl]
read_lef $tech/NangateOpenCellLibrary.tech.lef
read_lef $tech/NangateOpenCellLibrary.macro.mod.lef
read_liberty ../pin.lib
read_def layout.def
read_sdc $::env(TEST_SDC)
set_propagated_clock [all_clocks]
read_spef wires.spef
report_parasitic_annotation -report_unannotated
stamp annotate
survey
stamp replayed
