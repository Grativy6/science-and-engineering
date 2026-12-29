// Two digits at a time. Each offset is counted from the most significant
// digit of the current window. The next window advances by two digits.
module fold_byte(input wire [63:0] window, output wire [7:0] check_byte);
    function automatic [3:0] twice(input [3:0] a);
        twice={a[2:0],1'b0} ^ (a[3] ? 4'h3 : 4'h0);
    endfunction
    function automatic [3:0] half(input [3:0] a);
        half={1'b0,a[3:1]} ^ (a[0] ? 4'h9 : 4'h0);
    endfunction
    function automatic [3:0] mix(input [63:0] w);
        mix=twice(w[59:56] ^ w[27:24] ^ w[11:8]) ^
            half(w[51:48] ^ w[43:40] ^ w[31:28]) ^
            twice(twice(w[35:32])) ^ w[19:16] ^ w[3:0];
    endfunction
    assign check_byte=~{mix(window),mix({window[59:0],window[63:60]})};
endmodule
