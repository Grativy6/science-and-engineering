// Isolated comparison. The installed grant never commands two loads.
// Here only, both modules receive the exact same local test waveform.
module lampname_twins;
    reg clk=0,run=0,arm=0,issue=0,driver=0,eye=0;
    reg [1:0] target;
    reg [127:0] challenge;
    wire va,vb;
    wire [136:0] a,b;
    lampname_origin #(.ID(1)) one(clk,run,arm,issue,driver,eye,target,challenge,va,a);
    lampname_origin #(.ID(2)) two(clk,run,arm,issue,driver,eye,target,challenge,vb,b);
    integer file,j;
    task tick; begin #4;clk=1;#2;clk=0;#4;end endtask
    initial begin
        file=$fopen("twins.txt","r");
        for(j=1;j<=2;j=j+1)begin
            run=1;#1;run=0;#1;tick;
            target=j;
            if($fscanf(file,"%h",challenge)!=1)$fatal(1,"missing input");
            run=1;arm=1;tick;arm=0;
            issue=1;tick;issue=0;
            // Changing every live context pin must not move the stored vote.
            target=3-j;challenge=~challenge;
            #1;driver=1;#1;driver=0;#1;eye=1;#1;eye=0;
            tick;tick;tick;
            if(!va || !vb || a[4:0]!=9 || b[4:0]!=9 || a[136:7]!=b[136:7])$fatal(1,"twin");
            $display("twin %0d %h %h",j,a,b);
        end
        $finish;
    end
endmodule
