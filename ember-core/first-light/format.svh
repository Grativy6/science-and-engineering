// Packed internal wires shared by the arithmetic scanner and selector.
`ifndef FIRST_LIGHT_FORMAT
`define FIRST_LIGHT_FORMAT
typedef struct packed {
    logic [3:0] kind;
    logic [2:0] p,q;
    logic [8:0] x,y;
    logic [7:0] trays,width;
    logic [3:0] last;
    logic [35:0] a,b;
    logic [111:0] rows;
    logic [10:0] slots;
    logic [8:0] span;
    logic possible;
} wake_block_t;
typedef struct packed {
    logic [32:0] origin;
    logic [7:0] width,rel;
    logic [2:0] capacity;
    logic [3:0] mode;
    logic [2:0] p,q;
    logic [8:0] x,y;
    logic [7:0] trays;
    logic [3:0] last;
    logic [20:0] aa,bb;
    logic [111:0] ranges;
} wake_fields_t;
`endif
