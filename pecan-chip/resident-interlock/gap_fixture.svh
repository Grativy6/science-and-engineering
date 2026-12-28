    // Output of a local electrical contact and an optical front end.
    // Neither comes from the remote command logic. The actual face is
    // still a separate test-only signal. One wire returns the permission.
    reg [5:0] drive_tap,pickup;
    reg panel_supply,reference_b,direct_link,wire_open,stale_high;
    wire send,commission;
    // Each fixture slot is 16 simulator units. A continuous assignment
    // with inertial delay 40 rejects a 1- or 2-slot pulse. The immediate
    // path tests what changes if the live wire carries every transition.
    wire slow;
    assign #40 slow=send;
    wire returned=run && !wire_open && (stale_high || (direct_link?send:slow));
    integer arms,enabled_at,first_contact,first_return;
    integer drove_at;
    reg before_send,before_return,issued;
    always @(negedge send)
        if(active && arms && first_contact<0)first_contact=$time-drove_at;
    always @(negedge returned)
        if(active && arms && first_return<0)first_return=$time-drove_at;
    gap_reader #(.MODE(KIND)) dut(.pending(pending_check),.*);
