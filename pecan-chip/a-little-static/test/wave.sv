// No noise value, true source, disturbance mask or expected result reaches
// a DUT. The same signed disturbance is applied to each matching driver
// in the fixture. Each DUT gets only its own delivered sensor readings.
module wave;
    reg clk=0,run=0;
    reg [263:0] xs,ys;
    reg [32:0] selections;
    reg [824:0] qa,qb,qc;
    reg [98:0] status;
    integer f,n,i,k,invalid,cut;
    wire [7:0] x=xs[7:0],y=ys[7:0];
    wire [4:0] a=(k==invalid)?5'b01111:{5{!selections[0]}};
    wire [4:0] b=(k==invalid)?5'b10000:{5{selections[0]}};
    wire [2:0] done,yes;
    wire [62:0] s0,s1,s2;
    far_reader original(clk,run,x,y,a,b,qa[24:0],status[2:0],done[0],yes[0],s0);
    step7 shifted(clk,run,x,y,a,b,qb[24:0],status[2:0],done[1],yes[1],s1);
    step11 grouped(clk,run,x,y,a,b,qc[24:0],status[2:0],done[2],yes[2],s2);
    task tick;
        begin #10;clk=1;#7;clk=0;#3;end
    endtask
    task quiet;
        begin if({done,yes,s0,s1,s2}!==0)$fatal(1,"stale %d slot %d",i,k);end
    endtask
    initial begin
        f=$fopen("samples.txt","r");if(!f)$fatal(1,"no stimuli");n=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %h %h %h %h %d %d",i,xs,ys,selections,qa,qb,qc,status,invalid,cut)==10)begin
                if(i!=n)$fatal(1,"order");
                run=0;tick;quiet;run=1;
                for(k=0;k<33;k=k+1)begin
                    if(k==cut)begin run=0;#2;quiet;end
                    tick;
                    if(k==cut)run=1;
                    if(k<32 || cut>=0)quiet;
                    xs=xs>>8;ys=ys>>8;selections=selections>>1;
                    qa=qa>>25;qb=qb>>25;qc=qc>>25;status=status>>3;
                end
                if(cut<0 && done!==7)$fatal(1,"missing decision");
                $display("R %0d %x %x %016h %016h %016h",i,done,yes,s0,s1,s2);
                n=n+1;
            end
        end
        $display("PASS %d clocked frames",n);$finish;
    end
endmodule
