// External signature verification supplies an atomic set of fields.
// No verdict is connected to the existing actuator path.
module lampname_trial;
    reg clk=0,run=0,arm,release_req,cancel,offer;
    reg [1:0] target,signed_by,source,for_lamp;
    reg [127:0] challenge,returned_turn;
    reg [4:0] observed;
    wire accept,complete,confirmed,open;
    wire [1:0] have;
    wire [4:0] a,b;
    lampname_check dut(.*);
    integer file,count,index,n,j,q;
    reg accepted;
    initial begin
        file=$fopen("delivery.txt","r");count=0;
        while(!$feof(file))begin
            if($fscanf(file,"%d %d",index,n)==2)begin
                for(j=0;j<n;j=j+1)begin
                    q=$fscanf(file,"%d %d %d %d %d %d %d %d %d %h %h %h",
                        run,arm,release_req,cancel,offer,target,signed_by,source,for_lamp,challenge,returned_turn,observed);
                    if(q!=12)$fatal(1,"frame");
                    #3;accepted=accept;clk=1;#2;
                    $display("read %0d %0d %0d %0d %0d %0d %0d %0d %0d",index,j,accepted,have,a,b,complete,confirmed,open);
                    clk=0;#2;
                end
                count=count+1;
            end
        end
        $display("PASS %0d",count);$finish;
    end
endmodule
