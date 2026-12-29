// The fault controls are confined to this fixture. Each physical link
// starts downstream of the actual five_join. The receiver never gets the
// mask, expected outcome, or the undamaged analog codes from the driver.
module wires;
    reg clk=0,run=0;
    reg [263:0] xs,ys,errors,extra;
    reg [824:0] qx;
    reg [164:0] masks;
    reg [32:0] choices;
    integer f,i,k,dropped,reset_at,n;
    wire [7:0] x=xs[7:0],y=ys[7:0];
    wire side=choices[0];
    wire [4:0] ea=k==dropped ? 5'b00001 : {5{~side}};
    wire [4:0] eb=k==dropped ? 5'b11110 : {5{side}};
    wire [7:0] tx,pa,pb,ptx;
    pilot_launch adapter(clk,run,x,y,pa,pb);
    five_join full(x,y,ea,eb,tx);
    five_join modulated(pa,pb,ea,eb,ptx);
    wire [7:0] other=side ? x : y;
    wire [7:0] pother=side ? pa : pb;
    wire [7:0] m={3'b0,masks[4:0]};
    // Where the wires cross. Each delivered value is sampled only once.
    wire [7:0] arrived=((tx & ~m)|(other & m)) ^ errors[7:0];
    wire [7:0] pilot_arrived=((ptx & ~m)|(pother & m)) ^ errors[7:0] ^ extra[7:0];
    wire [24:0] samples;
    genvar j;
    generate for(j=0;j<5;j=j+1)begin: line
        // Choose one scalar driver level as a unit before adding the
        // fixture's digitizer disturbance. No separate tag pin.
        wire [4:0] primary={side,tx[j],3'b100};
        wire [4:0] alt={~side,other[j],3'b100};
        assign samples[5*j+:5]=(m[j]?alt:primary) ^ {1'b0,errors[j],3'b000} ^ qx[5*j+:5];
    end endgenerate
    wire [3:0] done,yes;
    wire [62:0] s0,s1,s2,s3;
    every_reader prior(clk,run,arrived,done[0],yes[0],s0);
    echo_reader echo(clk,run,x,y,ea,eb,arrived,done[1],yes[1],s1);
    pilot_reader pilot(clk,run,x,y,ea,eb,pilot_arrived,done[2],yes[2],s2);
    far_reader farend(clk,run,x,y,ea,eb,samples,arrived[7:5],done[3],yes[3],s3);
    reg [4:0] va,vb;
    task tick;
        begin #10;clk=1;#7;clk=0;#3;end
    endtask
    task quiet;
        begin if({done,yes,s0,s1,s2,s3}!==0)$fatal(1,"premature output %d slot %d",i,k);end
    endtask
    initial begin
        f=$fopen("wires.txt","r");if(!f)$fatal(1,"wires.txt");n=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %h %h %h %h %d %d",i,xs,ys,choices,masks,errors,extra,qx,dropped,reset_at)==10)begin
                if(n!=i)$fatal(1,"order");
                run=0;tick;quiet;run=1;
                for(k=0;k<33;k=k+1)begin
                    if(k==reset_at)begin run=0;#2;quiet;end
                    case(k)
                        25:va=21;26:va=6;27:va=19;28:va=24;
                        29:va=13;30:va=30;31:va=11;default:va=0;
                    endcase
                    vb=va==0 ? 0 : ~va;
                    #2;
                    if((reset_at<0||k<reset_at) && (pa!==(x^{3'b0,va}) || pb!==(y^{3'b0,vb})))
                        $fatal(1,"wrong transmitted pilot %d slot %d",i,k);
                    tick;
                    if(k==reset_at)run=1;
                    if(k<32||reset_at>=0)quiet;
                    xs=xs>>8;ys=ys>>8;choices=choices>>1;masks=masks>>5;
                    errors=errors>>8;extra=extra>>8;qx=qx>>25;
                end
                if(reset_at<0 && done!==15)$fatal(1,"missing result %d",i);
                $display("F %0d %01h %01h %016h %016h %016h %016h",i,done,yes,s0,s1,s2,s3);
                n=n+1;
            end
        end
        $display("PASS clocked %0d",n);$finish;
    end
endmodule
