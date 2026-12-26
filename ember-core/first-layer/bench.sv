module check_mac;
 reg [31:0] a,b,c,want;
 wire [31:0] y;
 wire fault;
 integer fd,n,k,code;
 row_mac dut(.*);
 initial begin
    fd=$fopen("mac.txt","r"); if (!fd) $fatal(1,"mac file");
    k=0;
    while(!$feof(fd))begin
        n=$fscanf(fd,"%h %h %h %h %d\n",a,b,c,want,code);
        if(n!=5)$fatal(1,"format");
        #1;
        if (fault!==code[0] || (!code && y!==want))$fatal(1,"MAC %d %h %h %h got %h expected %h fault %d",k,a,b,c,y,want,fault);
        k=k+1;
    end
    $display("PASS %0d MAC vectors",k);$finish;
 end
endmodule

module check_curve;
 reg [31:0] arg,want;
 reg hyper;
 reg [48:0] q0,q1;
 wire [17:0] index_q;
 wire [31:0] y;
 wire fault;
 integer fd,n,k,addr;
 row_curve dut(.*);
 initial begin
    fd=$fopen("curve.txt","r"); if (!fd) $fatal(1,"curve file");
    k=0;
    while(!$feof(fd))begin
        n=$fscanf(fd,"%h %d %d %h %h %h\n",arg,hyper,addr,q0,q1,want);
        if(n!=6)$fatal(1,"format");
        #1;
        if(fault||y!==want||index_q!==addr[17:0])$fatal(1,"curve %d input %h got %h expected %h fault %d",k,arg,y,want,fault);
        k=k+1;
    end
    $display("PASS %0d curve vectors",k);$finish;
 end
endmodule
