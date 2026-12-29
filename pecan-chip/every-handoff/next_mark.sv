// One extrapolation from 13 consecutive symbols in GF(32).
// Oldest first, polynomial x^5 + x^2 + 1, weights 27 1 20 3 8 26 23 12 21 16 20 31 11.
module next_mark(input wire [64:0] history, output wire [4:0] predicted);
    assign predicted[0] = ^(history & 65'h070ea2432d9b969f5);
    assign predicted[1] = ^(history & 65'h0f150686df16253eb);
    assign predicted[2] = ^(history & 65'h1824ed4e17b7d4e22);
    assign predicted[3] = ^(history & 65'h1141989cab6ea1865);
    assign predicted[4] = ^(history & 65'h03837129d6dd4b4ea);
endmodule
