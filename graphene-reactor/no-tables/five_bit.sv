// Between Ticks, 31-group implementation. All constants belong to the
// stated sensor calibration. No memory arrays. Number 31 is the idle code.
module tick_arithmetic(
    input wire [21:0] first,
    input wire [4:0] code,
    output reg [4:0] encoded,
    output reg [22:0] cutoff
);
    function automatic [4:0] leading(input [21:0] x);
        reg [21:0] t;
        begin
            t=x;
            leading=0;
            if (|t[21:16]) begin t=t>>16; leading[4]=1; end
            if (|t[15:8])  begin t=t>>8;  leading[3]=1; end
            if (|t[7:4])   begin t=t>>4;  leading[2]=1; end
            if (|t[3:2])   begin t=t>>2;  leading[1]=1; end
            leading[0]=t[1];
        end
    endfunction

    wire right_side=(first>=22'd1751808);
    wire [21:0] distance= right_side ? 22'd1948416-first : first-22'd1153925;
    wire [4:0] k=leading(distance);
    wire [4:0] b=k-5'd10;
    wire [4:0] high_band=b+{4'b0, (distance > (22'd1536 << b))};
    wire [21:0] top_two=distance >> (k-5'd1);

    always @* begin
        if (first<22'd1153926) encoded=0;
        else if (first>=22'd1946880) encoded=30;
        else if (right_side) encoded=5'd30-high_band;
        else if (k<3) encoded=k+5'd1;
        else if (k<6) encoded=(k<<1)-5'd2+{4'b0,top_two[0]};
        else if (k<18) encoded=k+5'd4;
        else encoded=22;
    end

    wire [4:0] expn=(code<=9) ? (code>>1)+5'd1 : code-5'd4;
    wire [22:0] power_of_two=23'd1 << expn;
    wire [22:0] start_n=power_of_two+
                         ((code<=9 && code[0]) ? (power_of_two>>1) : 23'd0);
    always @* begin
        if (code==0) cutoff=0;
        else if (code<=3) cutoff=23'd5432408+(23'd1<<code);
        else if (code<=22) cutoff=23'd5432410+start_n+(start_n>>1);
        else if (code<=30) cutoff=23'd6400436-(23'd1536<<(5'd30-code));
        else cutoff=23'h7fffff; // don't use while idle
    end
endmodule

// Synchronous interface. The consumer samples result_valid and is_middle
// at the rising edge that accepts the second code. No response buffer.
// A transfer occurs only when that input's valid AND ready are high.
// Producers hold unaccepted offers stable and flush old offers on reset.
// No tags exist here. Both sides must preserve the same sample pairing.
module five_bit(
    input wire clk, reset_n,
    input wire first_valid, input wire [21:0] first,
    input wire second_valid, input wire [22:0] second,
    output wire first_ready, second_ready, result_valid, is_middle
);
    localparam [4:0] IDLE=5'd31;
    reg [4:0] saved;
    wire [4:0] encoded;
    wire [22:0] cutoff;
    tick_arithmetic arithmetic(first,saved,encoded,cutoff);

    assign first_ready=reset_n && (saved==IDLE);
    assign second_ready=reset_n && (saved!=IDLE);
    assign result_valid=second_ready && second_valid;
    assign is_middle=result_valid && (second>=cutoff);

    always @(posedge clk or negedge reset_n) begin
        if (!reset_n) saved<=IDLE;
        else if (first_ready && first_valid) saved<=encoded;
        else if (result_valid) saved<=IDLE;
    end
endmodule
