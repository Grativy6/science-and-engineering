// Choose an arbitrary physical slot at reset. It remains fixed throughout
// this proof. The tag is a mathematical label on a write event, not a
// physical bit in the machine. Advance makes the completed bank prior.
    reg watch_side;
    reg [11:0] watch_slot;
    reg [1:0] status;
    wire [12:0] chosen=(watch_side?13'd2492:13'd0)+watch_slot;
    always @(posedge clk)begin
        if(!reset_n)begin
            watch_side<=chosen_side;
            watch_slot<=chosen_slot<2492?chosen_slot:0;
            status<=0;
        end else if(write_pair && actual_w==chosen)status<=1;
        else if(cmd_end)status<=status==1?2:0;
    end
    wire previous_bank=position==1;
    wire [1:0] goal=watch_side==previous_bank ? (position==0?0:2):
                    (watch_slot<filled?1:0);
    wire paired=watch && watch_addr==chosen;
    wire location_ok=watch_slot<2492 && status==goal &&
        !crossed && watch==(active_h || active_n || active_c || checking) &&
        (!watch || (watch_addr==actual_h && watch_addr==actual_c && watch_addr<4984)) &&
        (!paired || status==(active_h || active_c ? 2:1));
