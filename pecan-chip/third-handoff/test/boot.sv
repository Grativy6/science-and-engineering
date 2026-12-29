// Each line is a separate specimen in this behavioral test fixture.
// A direct injection resets the modeled row only between specimens.
module bench_boot;
    reg clk=0,ena=0,rst_n=0;
    reg [7:0] ui_in=0,uio_in=0;
    wire [7:0] uo_out,uio_out,uio_oe;
    tt_um_pecan_wafer chip(.*);
    integer f,i,k,ok,count,num;
    reg [143:0] links;
    reg [127:0] want,got;
    task tick;
        begin
            #10;clk=1;#6;
            if({uo_out[7],uio_out,uio_oe}!==0)$fatal(1,"lamp or pad active at boot");
            clk=0;#4;
        end
    endtask
    initial begin
        f=$fopen("rows.txt","r");if(!f)$fatal(1,"rows.txt");count=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %d %h",i,links,ok,want)==4)begin
                ena=0;ui_in=0;tick;
                chip.row.links=0;#1; // settle the previous specimen's lock wire
                for(k=0;k<144;k=k+1)if(links[k])chip.row.factory_set(k);
                if(chip.row.links!==links)$fatal(1,"fixture mismatch %d",i);
                ena=1;tick;ui_in=128;got=0;num=0;
                for(k=1;k<=176;k=k+1)begin
                    tick;
                    if(uo_out[4]!==((ok!=0)&&k>=144&&k<176))$fatal(1,"digit strobe %d step %d",i,k);
                    if(uo_out[5]!==((ok!=0)&&k==176))$fatal(1,"premature or missing ready %d step %d",i,k);
                    if(uo_out[4])begin
                        got={got[123:0],uo_out[3:0]};num=num+1;
                    end else if(uo_out[3:0]!==0)$fatal(1,"residue");
                end
                if(chip.row.links!==links || got!==want || num!=(ok?32:0) || uo_out[6]!==(ok==0))
                    $fatal(1,"wrong status or word %d %h expected %h",i,got,want);
                $display("READ %0d %0d %032h",i,num,got);
                rst_n=1;ui_in=0;tick;
                if(!ok && uo_out!==8'h40)$fatal(1,"invalid release");
                rst_n=0;count=count+1;
            end
        end
        $display("PASS %0d boots",count);$finish;
    end
endmodule
