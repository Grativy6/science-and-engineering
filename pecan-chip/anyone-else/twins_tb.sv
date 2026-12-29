// Eight separate instances of the existing die. Every name is supplied by
// the same modeled factory calls. A controller sees independent outputs.
// The simulated fixture is a separate, clocked module.
module twins_tb;
    reg clk=0,ena=0,rst_n=0;
    reg [7:0] ui_in=0,uio_in=0;
    reg [143:0] memory [0:7];
    wire [7:0] digits [0:7];
    wire [7:0] data [0:7];
    wire [7:0] oe [0:7];
    genvar g;
    generate for(g=0;g<8;g=g+1) begin: sample_bank
        tt_um_pecan_wafer chip(.uo_out(digits[g]),.uio_oe(oe[g]),.uio_out(data[g]),.*);
        integer j;
        initial begin
            #2;
            for(j=0;j<144;j=j+1) if(memory[g][j])chip.row.factory_set(j);
        end
    end endgenerate
    integer f,i,t,p,k,cases,L,R,idx;
    reg clear=1,sample=0;
    reg [31:0] lm,rm;
    reg [127:0] left_tag,right_tag,observed;
    wire [3:0] left=digits[L][3:0],right=digits[R][3:0];
    wire l_present=lm[idx] && digits[L][4];
    wire r_present=rm[idx] && digits[R][4];
    wire [3:0] heard;
    wire done,ordinary,balanced,legal,different,changed,same_fixed,same_complete;
    desk receiver(.*);
    task pulse;
      begin
        #10;clk=1;#6;
        for(k=0;k<8;k=k+1)
          if({oe[k],data[k],digits[k][7]}!==0)$fatal(1,"pad or lamp active");
        clk=0;#4;
      end
    endtask
    initial begin
        $readmemh("otp.hex",memory);
        f=$fopen("tests.txt","r");if(!f)$fatal(1,"tests.txt missing");
        cases=0;
        #5;
        while(!$feof(f))begin
            if($fscanf(f,"%d %d %d %h %h",i,L,R,lm,rm)==5)begin
                clear=1;sample=0;idx=0;
                ui_in=0;ena=0;pulse;ena=1;pulse;
                clear=0;ui_in=8'h80;
                observed=0;left_tag=0;right_tag=0;
                for(t=1;t<=176;t=t+1)begin
                    if(t>=145)begin
                        idx=t-145;sample=1;#1;
                        if(digits[L][6:4]!==3'b001 || digits[R][6:4]!==3'b001)$fatal(1,"source not emitting");
                        observed={observed[123:0],heard};
                        left_tag={left_tag[123:0],left};
                        right_tag={right_tag[123:0],right};
                    end
                    pulse;
                    if(done!==(t==176))$fatal(1,"frame length");
                    if(t<176 && (same_fixed!==0 || same_complete!==0 || legal!==0))$fatal(1,"early result");
                    if(t==175)$display("LAST %0d %b%b",i,different,changed);
                end
                for(p=0;p<8;p=p+1)if(digits[p][6:4]!==3'b010)$fatal(1,"die failed to start");
                $display("CASE %0d %032h %032h %032h %b%b%b%b%b%b%b",i,left_tag,right_tag,observed,ordinary,balanced,legal,different,changed,same_fixed,same_complete);
                sample=0;cases=cases+1;
            end
        end
        $display("PASS %0d complete frames",cases);
        $finish;
    end
endmodule
