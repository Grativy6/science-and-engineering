module socket_trial;
    reg clk=0,run,restore,owner_change,arm,release_req,cancel,offer,history_ok,at_issue;
    reg [1:0] target,identity,source,for_lamp;
    reg [127:0] challenge,returned_turn;
    reg [4:0] observed;
    wire past,live,change_now,accept,complete,confirmed,open,current;
    wire [1:0] have;
    wire [4:0] a,b;
    socket_reader dut(.*);
    reg saved,picked,swapped,took;
    integer file,i,j,n,cnt,read;
    initial begin
        file=$fopen("cases.txt","r");cnt=0;
        while(!$feof(file))begin
            if($fscanf(file,"%d %d",i,n)==2)begin
                for(j=0;j<n;j=j+1)begin
                    read=$fscanf(file,"%d %d %d %d %d %d %d %d %d %d %d %d %d %h %h %h",
                         run,restore,owner_change,arm,release_req,cancel,offer,history_ok,at_issue,
                         target,identity,source,for_lamp,challenge,returned_turn,observed);
                    if(read!=16)$fatal(1,"incomplete row");
                    #3;saved=past;picked=live;swapped=change_now;took=accept;
                    clk=1;#2;
                    $display("obs %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",i,j,
                          saved,picked,swapped,took,current,have,a,b,complete,confirmed);
                    clk=0;#2;
                end
                cnt=cnt+1;
            end
        end
        $display("PASS %0d",cnt);$finish;
    end
endmodule
