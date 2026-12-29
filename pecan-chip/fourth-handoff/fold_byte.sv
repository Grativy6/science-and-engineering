// A window is 16 four-bit digits, most significant first.
// For each output use the cyclic row 1 0 2 0 1 1 0 1 0 9 1 0 1 2 D 1.
// One digit rotates for the second output. Half twice multiplies by D.
module fold_byte(input wire [63:0] window, output wire [7:0] check_byte);
    function automatic [3:0] twice(input [3:0] a);
        twice={a[2:0],1'b0} ^ (a[3] ? 4'h3 : 4'h0);
    endfunction
    function automatic [3:0] half(input [3:0] a);
        half={1'b0,a[3:1]} ^ (a[0] ? 4'h9 : 4'h0);
    endfunction
    function automatic [3:0] mix(input [63:0] w);
        mix=w[63:60] ^ w[47:44] ^ w[43:40] ^ w[35:32] ^
            w[23:20] ^ w[15:12] ^ w[3:0] ^
            twice(w[55:52] ^ w[11:8]) ^
            half(w[27:24] ^ half(w[7:4]));
    endfunction
    assign check_byte=~{mix(window),mix({window[59:0],window[63:60]})};
endmodule
