// Exercise one actual serial receiver with digit choices fixed by the fixture.
// Every boundary is between complete nibbles. No pick signal reaches the reader.
module bench_link;
    reg clk=0,clear=0,sample=0;
    reg [3:0] digit;
    wire complete,accepted;
    wire [62:0] serial;
    third_reader rx(.*);
    reg [127:0] a,b,seen;
    reg [62:0] want;
    reg [31:0] mask;
    integer f,n,j,ok,i,total;
    task tick;begin #10;clk=1;#5;clk=0;#5;end endtask
    initial begin
        f=$fopen("orders.txt","r");if(!f)$fatal(1,"orders.txt");total=0;
        while(!$feof(f))begin
            if($fscanf(f,"%d %h %h %h %d %h",i,a,b,mask,ok,want)==6)begin
                clear=1;sample=0;digit=0;seen=0;tick;clear=0;
                for(j=0;j<32;j=j+1)begin
                    if(i%91==0 && j%6==2)begin sample=0;digit=0;tick;end
                    digit=mask[j]?a[127-j*4-:4]:b[127-j*4-:4];
                    seen={seen[123:0],digit};sample=1;tick;
                    if(complete!==(j==31) || (j<31 && {serial,accepted}!==0))
                        $fatal(1,"early or late answer %d %d",i,j);
                end
                if(accepted!==(ok!=0)||serial!==want)$fatal(1,"bad receiver output %d",i);
                $display("FRAME %0d %032h %0d %016h",i,seen,accepted,serial);
                total=total+1;
            end
        end
        $display("PASS %0d frames",total);$finish;
    end
endmodule
