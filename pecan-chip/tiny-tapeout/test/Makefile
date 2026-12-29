TOP=tile_tb
.PHONY: test
test:
	iverilog -g2012 -s $(TOP) -o simulation.vvp ../src/project.sv tile_tb.sv
	vvp simulation.vvp > result.log
	grep '^PASS ' result.log
