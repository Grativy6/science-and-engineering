.PHONY: test
test:
	iverilog -g2012 -s tile_tb -o simulation.vvp ../src/project.sv tile_tb.sv
	vvp simulation.vvp > result.log
	grep '^PASS 74926 cycles 10096 full-byte checks' result.log
