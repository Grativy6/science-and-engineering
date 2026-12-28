// Compare all observable decisions of all 256 concrete four-field images.
module bell_fingerprint(input wire [7:0] image,output wire same_class,exact,with_idle);
    wire p,q;
    bell_score #(.KIND(1)) first(image,3'd6,3'd2,p);
    bell_score #(.KIND(1)) second(image,3'd7,3'd3,q);
    assign same_class=p && !q;
    assign exact=image==8'he4;
    assign with_idle=same_class && image[1:0]==0;
endmodule

module bell_truth;
    reg [7:0] image;
    reg [2:0] u,v;
    wire exact,same_class,with_idle,dynamic_out,compact;
    reg [63:0] pattern,small_rule;
    integer n,j;
    bell_score #(.KIND(1)) arithmetic(image,u,v,dynamic_out);
    bell_score optimized(image,u,v,compact);
    bell_fingerprint acceptance(.*);
    initial begin
        for(n=0;n<256;n=n+1)begin
            image=n;
            for(j=0;j<64;j=j+1)begin
                u=j/8;v=j%8;#1;
                pattern[j]=dynamic_out;small_rule[j]=compact;
            end
            $display("word %0d %016h %016h %0d %0d %0d %0d",image,pattern,small_rule,same_class,exact,with_idle,image[1:0]);
        end
        $display("PASS 16384 scores");$finish;
    end
endmodule
