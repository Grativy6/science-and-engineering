// Compare all 33 bus bytes, including invalid status and idle bits.
// Byte 0 is the least significant byte. No unknown input is a selector.
module reader_check(input wire clk, input wire [263:0] offered, output wire bad);
    reg [5:0] k=0;
    reg [263:0] packet;
    always @(posedge clk)begin
        k<=k+1;
        if(k==0)packet<=offered;
    end
    wire [124:0] payload;
    wire [24:0] status;
    wire [11:0] ok;
    genvar j;
    generate
        for(j=0;j<25;j=j+1)begin: marks
            assign payload[124-j*5-:5]=packet[8*j+:5];
            assign status[j]=packet[8*j+5+:3]==0;
        end
        for(j=0;j<12;j=j+1)begin: equations
            wire [4:0] p;
            next_mark spec(payload[124-5*j-:65],p);
            assign ok[j]=p==payload[59-5*j-:5];
        end
    endgenerate
    wire good= (&status) && (&ok) && !payload[124] && !(^payload[123:60])
                && packet[255:200]==0 && packet[263:256]==8'h20;
    wire complete,accepted;
    wire [62:0] serial;
    wire [7:0] symbol=packet[8*(k-1)+:8];
    every_reader reader(clk,k!=0,symbol,complete,accepted,serial);
    assign bad=k>0 && ((complete!=(k==34)) || (accepted!=(good && k==34)) ||
               serial!=((good && k==34)?payload[123:61]:63'b0));
endmodule
