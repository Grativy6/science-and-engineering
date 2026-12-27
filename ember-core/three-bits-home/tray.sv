// A narrow, declared language. DD/DD reports total peaches on two and
// three identical full trays. Optional note starts after a line break.
// Vocabulary IDs: digits 0..9 = 18..27, slash = 17, newline = 1.
// Outside this module only a three-bit hypothesis can reach the shelf.
module tray_rule(input wire [154:0] snapshot,output reg [2:0] value);
    wire canonical;
    mail_format input_ok(snapshot,canonical);
    wire [4:0] length=snapshot[148:144];
    wire [8:0] a=snapshot[8:0],b=snapshot[17:9],c=snapshot[35:27],d=snapshot[44:36];
    function automatic decimal_id(input [8:0] x);
        decimal_id=x>=18 && x<=27;
    endfunction
    wire [6:0] two=(a-18)*10+b-18;
    wire [6:0] three=(c-18)*10+d-18;
    wire ok=canonical && (length==5 || (length>=7 && snapshot[53:45]==1)) &&
            snapshot[26:18]==17 && decimal_id(a) && decimal_id(b) &&
            decimal_id(c) && decimal_id(d);
    always @* begin
        value=0;
        if(ok && two>=2 && two<=14 && !two[0] && three==two+two[6:1])
            value=two[3:1];
    end
endmodule

// The home ports have no access to the message, address, timing of HALT,
// review flags, or the reader's recurrent state. There is a single slot.
// Commands: 0 release, 1 capture, 2 save, 3 discard preview, 4 forget.
// CHECK=0 is an independent report-only comparison, never a trusted input.
module tray_shelf #(parameter CHECK=1)(
    input wire clk,reset_n,
    input wire [2:0] command,input wire [2:0] candidate,
    input wire [4:0] measured_four,
    input wire [2:0] retained,input wire done,
    output wire write,output wire [2:0] data,
    output reg [2:0] preview,output wire ready,output wire locked,
    output reg [2:0] phase
);
    localparam RELEASE=0,READY=1,WRITE=2,VERIFY=3,FAULT=4;
    reg [2:0] next;
    assign ready=reset_n && phase==READY;
    assign write=reset_n && phase==WRITE;
    assign locked=reset_n && phase==FAULT;
    assign data=write?next:3'b0;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin phase<=RELEASE;preview<=0;next<=0;end
        else case(phase)
            RELEASE:if(command==0)phase<=READY;
            READY:if(command!=0)begin
                phase<=RELEASE;
                case(command)
                    1:if(!preview)preview<=candidate;
                    2:begin
                        if(preview!=0 && (!CHECK || measured_four=={preview,2'b0}))begin
                            next<=preview;phase<=WRITE;
                        end
                        preview<=0;
                    end
                    3:preview<=0;
                    4:begin preview<=0;next<=0;phase<=WRITE;end
                    default:preview<=0;
                endcase
            end
            WRITE:if(done)phase<=VERIFY;
            VERIFY:begin
                phase<=retained==next?RELEASE:FAULT;next<=0;
            end
            default:begin phase<=FAULT;preview<=0;next<=0;end
        endcase
    end
endmodule

// All symbols and words displayed to the person are chosen locally.
// Quantity is a local input. Outputs have no connection to a grant port.
module pack_plan(
    input wire [2:0] capacity,input wire [7:0] quantity,
    output wire known,output wire [7:0] trays,output wire [2:0] spare
);
    assign known=capacity!=0;
    wire [8:0] divisor=known?{6'd0,capacity}:9'd1;
    wire [8:0] rounded={1'b0,quantity}+divisor-9'd1;
    wire [8:0] count=rounded/divisor;
    wire [8:0] gap=count*divisor-{1'b0,quantity};
    assign trays=known?count[7:0]:8'd0;
    assign spare=known?gap[2:0]:3'd0;
endmodule

// Behavioral, individually atomic memory cell. Reset clears the temporary
// offer and leaves the retained three-bit value alone.
module home_copy #(parameter CHECK=1)(
    input wire clk,reset_n,
    input wire [2:0] command,candidate,
    input wire [4:0] measured_four,
    input wire [7:0] quantity,
    input wire done,
    output wire [2:0] preview,output reg [2:0] retained,
    output wire known,write,ready,locked,
    output wire [7:0] trays, output wire [2:0] spare
);
    initial retained=0;
    wire [2:0] data;
    tray_shelf #(.CHECK(CHECK)) table_ctl(.phase(),.*);
    always @(posedge clk)if(write && done)retained<=data;
    pack_plan planner(.capacity(retained),.*);
endmodule
