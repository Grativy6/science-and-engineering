# Each directory contains a complete top with the same module name. Compile one at a time.
.PHONY: test amber-tag blue-tag companion-tag
test: amber-tag blue-tag companion-tag
amber-tag:
	iverilog -g2012 -s mask_tb -o amber.vvp amber/project.sv mask_tb.sv
	vvp amber.vvp +id=c45a97d0d3a6b17f83cf009ce4b92776
blue-tag:
	iverilog -g2012 -s mask_tb -o blue.vvp blue/project.sv mask_tb.sv
	vvp blue.vvp +id=445a97d0d3a6b17f83cf009ce4b92776
companion-tag:
	iverilog -g2012 -s bus_tb -o companion.vvp companion/project.sv bus_tb.sv
	vvp companion.vvp
