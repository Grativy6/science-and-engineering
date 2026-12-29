module test_host;
    reg clk=0,rst_n=1,proposal=0,owner_manifest_bit=0;
    reg slot_current=0,owner_grant=0,stop=0;
    reg [1:0] private_cue=0;
    wire report,review,spend;
`ifdef CHANGE
    localparam IMAGE=33;
`else
    localparam IMAGE=36;
`endif
`ifdef GATES
    one_bit_in dut(.*);
`else
    one_bit_in #(.IMAGE(IMAGE)) dut(.*);
`endif
    integer f,n,i,j,program_id,cue;
    reg [3:0] phases[0:3];
    reg [127:0] manifest,tag;
    reg [1:0] expected,res;
    reg go;
    task tick;
        begin #8;clk=1;#5;clk=0;#4;end
    endtask
    initial begin
        f=$fopen("cases.txt","r");n=0;if(!f)$fatal(1,"cases");
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %d %d %d %d %d %b",program_id,manifest,cue,phases[0],phases[1],phases[2],phases[3],expected)==8 && program_id==IMAGE)begin
                rst_n=0;tick;rst_n=1;tag=0;
                for(i=127;i>=0;i=i-1)begin
                    owner_manifest_bit=manifest[i];#3;tag={tag[126:0],report};
                    if(review!==0 || spend!==0)$fatal(1,"boot");
                    tick;
                end
                private_cue=cue;
                for(j=0;j<4;j=j+1)begin
                    {stop,owner_grant,slot_current,proposal}=phases[j];#3;
                    if(j==1)res[1]=report;
                    if(j==2)go=spend;
                    if(j==3)res[0]=report;
                    if(review!==(j==1 && expected[1]) || spend!==(j==2 && expected[0]))$fatal(1,"local event");
                    tick;
                end
                if(res!==expected||go!==res[0])$fatal(1,"host divergence");
                $display("HOST %032h %02b",tag,res);n=n+1;
            end
        end
        $display("PASS %0d host histories",n);$finish;
    end
endmodule
