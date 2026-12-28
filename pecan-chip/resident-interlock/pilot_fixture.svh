    reg [5:0] drive_tap,pickup;
    reg panel_supply,reference_b,direct_link,wire_open,stale_high;
    reg [1:0] jam;
    reg lagged,prewire,tx_skip,rx_skip;
    reg tx_beat,rx_beat;
    wire [1:0] wire_out,alarm,scan_phase,wire_in;
    wire send,commission,frame_ok,returned;
    wire [1:0] full_yes,delayed,overdue;
    // Test-only substitution before the coded boundary. The encoder
    // downstream of this fault is still free to answer both probes.
    pilot_tx #(.STYLE(KIND)) witness(.beat(tx_beat),.run(run),.supply(panel_supply),
        .intact(1'b1),.symbol(full_yes));
    wire [1:0] encoded=prewire?full_yes:wire_out;
    assign #40 delayed=encoded;
    assign #88 overdue=encoded;
    wire [1:0] open_bias=KIND>=2?1:0;
    wire [1:0] pin=jam==1?1:jam==2?0:jam==3?2:wire_open?open_bias:
                   direct_link?encoded:lagged?overdue:delayed;
    // The binary controls interpret the injected middle as high.
    assign wire_in=KIND==3?pin:{1'b0,|pin};
    pilot_reader #(.STYLE(KIND)) dut(.pending(pending_check),.*);
    reg [1:0] seen_wire,transmitted,slot_before,alarm_before;
    reg previously_allowed,prior_send,prior_frame,beat;
    integer raised,first_hi,first_lo;
    integer stamp_at_release,wire_at_release;
    reg [1:0] alarm_at_release;
