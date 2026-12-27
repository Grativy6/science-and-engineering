    // Bisect the width range, counting the lower half in endpoint
    // order with the same hardware that built the original packet.
    reg [7:0] first_w,last_w;
    reg [8:0] g;
    reg [12:0] within_row;
    wire [8:0] width_sum={1'b0,first_w}+{1'b0,last_w};
    wire [7:0] middle=width_sum[8:1];
    wire spare=winner.kind==12;
    assign seek=stage==REPLAY && spare && first_w<last_w;
    wire choose_left=quot<seek_value;
    wake_block_t replay_item;
    always @* begin
        window=winner;
        window.width=first_w;
        window.trays=middle;
        window.rows[70:62]=g;
        replay_item=winner;
        if(spare)begin
            replay_item.width=first_w;
            replay_item.trays=first_w;
            replay_item.rows[52:40]={4'd0,winner.rows[61:53]};
        end
    end
    always @(posedge clk)begin
        if(!reset_n)begin first_w<=0;last_w<=0;g<=0;within_row<=0;end
        else if(match_here)begin
            first_w<=item.width;last_w<=item.trays;g<={1'b0,item.width};within_row<=0;
        end else if(seek)begin
            if(!seek_last)g<=g+1'b1;
            else if(choose_left)begin last_w<=middle;g<={1'b0,first_w};end
            else begin first_w<=middle+1'b1;g<={1'b0,middle}+1'b1;end
        end else if(stage==REPLAY && spare)within_row<=within_row+1'b1;
    end
