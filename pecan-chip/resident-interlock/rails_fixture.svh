    reg [5:0] drive_tap,pickup;
    reg panel_supply,reference_b,wire_open,prewire,freeze;
    reg [1:0] speed,force_mask,force_value;
    reg tx_beat,rx_beat;
    wire [1:0] wire_out,scan_phase,wire_in;
    wire [2:0] alarm;
    wire send,commission,frame_ok,returned;
    wire [1:0] full_yes,delayed;
    // Laboratory substitution of an incorrect decision before coding.
    rails_tx #(.STYLE(KIND)) witness(.beat(tx_beat),.run(run),.supply(panel_supply),
                                      .intact(1'b1),.symbol(full_yes));
    wire [1:0] encoded=prewire?full_yes:wire_out;
    assign #40 delayed[1]=encoded[1];
    assign #40 delayed[0]=encoded[0];
    // bit 1 delays A, bit 0 delays B. Faults are forced at the pickup.
    wire [1:0] pair_in=wire_open ? 2'b01 : (encoded & ~speed) | (delayed & speed);
    assign wire_in=(pair_in & ~force_mask) | (force_value & force_mask);
    rails_reader #(.STYLE(KIND)) dut(.pending(pending_check),.*);
    reg [1:0] seen_wire,transmitted,slot_before;
    reg [2:0] alarm_before,alarm_at_release;
    reg previously_allowed,prior_send,prior_frame,beat;
    integer raised,first_a,first_b;
    integer stamp_at_release,wire_at_release;
