module bank_test;
reg clk=0,rst_n=0,ena=1;
reg [7:0] ui_in,uio_in;
wire [7:0] uo_out,uio_out,uio_oe;
tt_um_pecan_station chip(.*);
integer f,n,i,j,p,d,mask,want,x;
initial begin
    f=$fopen("bank.txt","r");n=0;
    while(!$feof(f))begin
        if($fscanf(f,"%d %d %d %d %d %d",i,j,p,d,mask,want)==6)begin
            rst_n=p>=0;ui_in=p;uio_in=d;
            #20;clk=1;#40;
            if((uo_out&mask[7:0])!==(want[7:0]&mask[7:0]) || uio_out!==0 || uio_oe!==0)
               $fatal(1,"Mismatch case %0d step %0d addr %0d wanted %h mask %h got %h",i,j,p,want,mask,uo_out);
            if(mask)$display("response %0d %0d %0d %h",i,j,p,uo_out);
            #10;clk=0;#30;n=n+1;
        end
    end
    $display("PASS %0d",n);$finish;
end
endmodule
