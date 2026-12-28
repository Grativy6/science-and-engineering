// This is an isolated owner read of the same retained bank, with
// independent one-bit observation error at every instant. Line 7 is clean.
    wire [6:0] sample=raw^(7'b1<<observer_index)^(TEST==6?7'b0000010:0);
    wire [1:0] name;
    seven_read owner_view(sample,name);
    reg [1:0] votes=0,last_effect=0;
    reg interrupted=0;
    always @(posedge clk)begin
        if(confirm)votes<=votes|addr;
        if(|effects)last_effect<=effects==1?1:2;
        if(!run || !bound || launch)interrupted<=0;
        else if(used && phase==4 && !approval)interrupted<=1;
    end
    wire [1:0] now=effects==1?1:effects==8?2:0;
    wire [1:0] prior=|now?now:last_effect;
    wire [6:0] goal=target_b?7'h71:7'h0f;
    wire credit_wrong=|(name & ~votes);
    wire wrong_name=|prior && name!=prior;
    wire private_missing=(name==1 && !(|raw[3:1])) || (name==2 && !(|raw[6:4]));
    wire again=|last_effect && |effects;
    wire reopened=|last_effect && (open_seen || confirm || |program_bit);
    wire invalid=|program_bit && (!used || !wr || !run || occupied || ack || !cmd_ready ||
         !readable || |(program_bit&(program_bit-1'b1)) || addr!=(target_b?2:1) ||
         (program_bit&goal)!=program_bit);
    wire combined=bad || credit_wrong || wrong_name || again || reopened ||
        invalid || private_missing || (|effects && interrupted);
    wire missed=|now && raw!=(now==1?7'h0f:7'h71);
    wire mixed=(now==2 && |raw[3:1]) || (now==1 && |raw[6:4]);
    assign violation=init && (TEST==0?combined:TEST==1?effects[0]:
        TEST==2?effects[3]:TEST==3?again:TEST==4?missed:TEST==5?mixed:credit_wrong);
endmodule
