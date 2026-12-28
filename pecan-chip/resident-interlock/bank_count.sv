// Alternative progress encodings. bank_rules is extracted directly from
// bank_guard in bank_cost.py. Only 'alarm' leaves the measured wrapper.
module bank_counter #(parameter integer STYLE=1)(
    input wire clk,reset_n,advance,request,ack_h,ack_c,
    input wire [12:0] write_addr,
    input wire use_prev,use_new,use_cell,hbank,cbank,
    input wire [11:0] hrow,crow,job,col,
    output wire bad_now,lost,output wire [11:0] filled,
    output wire [1:0] position
);
    generate if(STYLE==0)begin: previous
        bank_guard original(.*);
    end else if(STYLE==1)begin: spare
        reg [1:0] phase;
        reg [11:0] count;
        assign position=phase;assign filled=count;assign lost=phase==3;
        bank_rules rule(.*);
        always @(posedge clk)begin
            if(!reset_n)begin phase<=0;count<=0;end
            else if(bad_now)phase<=3;
            else if(advance)begin phase<=phase==1?2:1;count<=0;end
            else if(request)count<=count+1'b1;
        end
    end else begin: packed_state
        reg [12:0] code;
        assign lost=code>=7479;
        assign position=code<2493?0:code<4986?1:2;
        wire [12:0] prefix=code-(position==0?13'd0:position==1?13'd2493:13'd4986);
        assign filled=prefix[11:0];
        bank_rules rule(.*);
        always @(posedge clk)begin
            if(!reset_n)code<=0;
            else if(bad_now)code<=8191;
            else if(advance||request)code<=code==7478?2493:code+1'b1;
        end
    end endgenerate
endmodule

module bank_watcher #(parameter integer STYLE=0)(
    input wire clk,reset_n,advance,request,ack_h,ack_c,
    input wire [12:0] write_addr,
    input wire use_prev,use_new,use_cell,hbank,cbank,
    input wire [11:0] hrow,crow,job,col,
    output wire alarm
);
    bank_counter #(.STYLE(STYLE)) counter(.bad_now(alarm),.lost(),.filled(),.position(),.*);
endmodule

module bank_equal #(parameter integer STYLE=1)(
    input wire clk,reset_n,advance,request,ack_h,ack_c,
    input wire [12:0] write_addr,
    input wire use_prev,use_new,use_cell,hbank,cbank,
    input wire [11:0] hrow,crow,job,col,
    output wire relation,same
);
    wire bad_now,lost,other_bad,other_lost;
    wire [11:0] filled,other_filled;
    wire [1:0] position,other_position;
    bank_guard original(.*);
    bank_counter #(.STYLE(STYLE)) smaller(.bad_now(other_bad),.lost(other_lost),
        .filled(other_filled),.position(other_position),.*);
    assign relation=lost==other_lost && (lost || (position<3 && filled<=2492 &&
                    filled==other_filled && position==other_position));
    assign same=relation && bad_now==other_bad;
endmodule

// A pair of abstract states with a constructive distinguishing continuation.
// Compare a single idle request, a current row or a previous row.
module bank_distinct(
    input wire [11:0] x,y,input wire [1:0] px,py,input wire dx,dy,
    output wire pair,distinct
);
    wire awake=!dx && !dy;
    assign pair=(dx || (x<=2492 && px<=2)) && (dy || (y<=2492 && py<=2)) &&
                (dx!=dy || (awake && (x!=y || px!=py)));
    wire use_new=awake && x!=y,use_prev=awake && x==y;
    wire [11:0] hrow=use_new ? (x<y?x:y):0;
    wire hbank=use_new ? (x<y ? py!=1:px!=1) : (px==1 || py==1);
    wire [11:0] job=use_new ? (hrow<1284 ? 1284:2492):0;
    wire [11:0] col=use_new ? (hrow<1284 ? hrow:hrow-12'd1284):137;
    wire left,right;
    wire reset_n=1,advance=0,request=0,ack_h=0,ack_c=0,use_cell=0,cbank=0;
    wire [12:0] write_addr=0;wire [11:0] crow=0;
    bank_rules a(.filled(x),.position(px),.lost(dx),.bad_now(left),.*);
    bank_rules b(.filled(y),.position(py),.lost(dy),.bad_now(right),.*);
    assign distinct=left!=right;
endmodule

module bank_walk;
    reg clk,reset_n,advance,request,ack_h,ack_c;
    reg [12:0] write_addr;
    reg [11:0] job;
    wire use_prev=0,use_new=0,use_cell=0,hbank=0,cbank=0;
    wire [11:0] hrow=0,crow=0,col=0;
    wire bad_now,lost;wire [11:0] filled;wire [1:0] position;
    bank_counter #(.STYLE(2)) test(.*);
    integer i,p,total;
    task tick;begin #1;clk=1;#1;clk=0;#1;end endtask
    initial begin
        clk=0;reset_n=0;advance=0;request=0;ack_h=0;ack_c=0;job=0;total=0;write_addr=0;
        tick();reset_n=1;
        for(p=0;p<3;p=p+1)begin
            for(i=0;i<=2492;i=i+1)begin
                if(lost || filled!==i || position!==p || test.packed_state.code!==2493*p+i)$fatal(1,"state");
                total=total+1;
                advance=i==2492;request=!advance;ack_h=request;ack_c=request;
                job=i;write_addr=(p==1?0:2492)+i;
                #1;if(bad_now!==0)$fatal(1,"unexpected stop");tick();
            end
        end
        if(position!=1 || filled)$fatal(1,"rollover");
        advance=0;ack_c=1;tick();ack_c=0;#1;
        if(!lost || !bad_now)$fatal(1,"no sticky fault");
        total=total+1;
        tick();if(!lost)$fatal(1,"lost fault");reset_n=0;tick();
        if(lost||filled||position)$fatal(1,"reset");
        $display("PASS %0d situations, rollover, sticky fault and reset",total);$finish;
    end
endmodule
