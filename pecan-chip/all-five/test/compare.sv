// Observe the same two isolated streams at an ideal per-wire selector.
// The old reader sees the merged bits. The new one owns the final switch.
// The third reader has a switch before a hidden split. It cannot tell.
// The fourth tests error distance on an already-rejected byte.
module compare;
    reg clk=0,run=0;
    reg [7:0] x,y;
    reg [4:0] sel;
    reg [7:0] damage;
    wire [7:0] heard={x[7:5],(x[4:0]&~sel)|(y[4:0]&sel)};
    wire [7:0] qualified;
    wire [3:0] done,yes;
    wire [62:0] old_id,new_id,stale_id,marker_id;
    every_reader blind(clk,run,heard,done[0],yes[0],old_id);
    all_five guarded(clk,run,x,y,~sel,sel,done[1],yes[1],new_id);
    // This boundary is misplaced. The port has already been mixed,
    // but only the upstream choice is visible to the on-chip switch.
    all_five stale(clk,run,heard,y,5'h1f,5'h00,done[2],yes[2],stale_id);
    five_join gate(x,y,~sel,sel,qualified);
    every_reader channel(clk,run,qualified^damage,done[3],yes[3],marker_id);
    integer f,i,k,n;
    reg [263:0] a,b;
    reg [164:0] route_bits;
    reg [7:0] error;
    task tick;
        begin #10;clk=1;#7;clk=0;#3;end
    endtask
    initial begin
        n=0;f=$fopen("compare.txt","r");
        if(!f)$fatal(1,"compare.txt");
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %h",i,a,b,route_bits,error)==5)begin
                run=0;tick;run=1;
                for(k=0;k<33;k=k+1)begin
                    x=a[7:0];y=b[7:0];sel=route_bits[4:0];damage=k==24?error:0;
                    a=a>>8;b=b>>8;route_bits=route_bits>>5;
                    tick;
                    if(k<32 && {done,yes,old_id,new_id,stale_id,marker_id}!==0)$fatal(1,"early reply");
                    if(k==24)$display("M %0d %02h %02h",i,heard,qualified);
                end
                if(done!==15)$fatal(1,"incomplete");
                $display("C %0d %01h %016h %016h %016h %016h",i,yes,old_id,new_id,stale_id,marker_id);
                n=n+1;
            end
        end
        $finish;
    end
endmodule
