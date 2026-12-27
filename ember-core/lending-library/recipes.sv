// Ten locally named facts. 0 = empty, otherwise the low code is value+1.
// Bits 15:10 grant the six particular calculations and output ports.
// There is no general "read by ID" operation on the application side.
module fact_type(input wire [3:0] id,input wire [9:0] value,
                 output reg valid,output reg [5:0] purposes);
    always @* begin
        valid=0;purposes=0;
        case(id)
          0:begin valid=value>=1 && value<=7;purposes=6'h0f;end // tray capacity
          1:begin valid=value<=255;purposes=6'h0f;end // fruit count
          2:begin valid=value>=1 && value<=8;purposes=6'h0a;end // trays/crate
          3:begin valid=value>=1 && value<=500;purposes=6'h0c;end // g/fruit
          4:begin valid=value<=1000;purposes=6'h0c;end // g/tray
          5:begin valid=value<=1000;purposes=6'h08;end // g/crate
          6:begin valid=value<=1000;purposes=6'h30;end // mL available
          7:begin valid=value>=1 && value<=500;purposes=6'h30;end // mL/serving
          8:begin valid=value>=1 && value<=31;purposes=6'h20;end // people
          9:begin valid=value>=1 && value<=1000;purposes=6'h20;end // mL/carton
          default:begin end
        endcase
    end
endmodule

// Each derived expression carries the intersection of all input permissions.
// The named end use is fixed by wiring, never a label supplied by the caller.
module library_policy(input wire [159:0] records,input wire [2:0] tool,
    output reg [9:0] uses,output reg [5:0] common,output wire pass);
    wire [5:0] rights[0:9];
    genvar j;
    generate for(j=0;j<10;j=j+1)begin: types
        wire [15:0] r=records[16*j+:16];
        wire [5:0] permitted;
        wire valid;
        fact_type kind(j[3:0],r[9:0]-10'd1,valid,permitted);
        assign rights[j]=valid && r[9:0]!=0 && !(|(r[15:10] & ~permitted)) ? r[15:10]:6'd0;
    end endgenerate
    wire [5:0] trays=rights[0]&rights[1];
    wire [5:0] crates=trays&rights[2];
    wire [5:0] net_weight=trays&rights[3]&rights[4];
    wire [5:0] shipment=crates&net_weight&rights[5];
    wire [5:0] servings=rights[6]&rights[7];
    wire [5:0] shopping=servings&rights[8]&rights[9];
    always @* begin
        case(tool)
          0:begin uses=10'h003;common=trays;end
          1:begin uses=10'h007;common=crates;end
          2:begin uses=10'h01b;common=net_weight;end
          3:begin uses=10'h03f;common=shipment;end
          4:begin uses=10'h0c0;common=servings;end
          5:begin uses=10'h3c0;common=shopping;end
          default:begin uses=0;common=0;end
        endcase
    end
    assign pass=|(common & (6'b000001<<tool));
endmodule

// Final arithmetic is physically downstream of the access decision.
// A denied or irrelevant operand is driven to zero before use.
module library_math(input wire [159:0] records,input wire [9:0] uses,
        input wire enabled,input wire [2:0] tool,output reg [39:0] result);
    wire [9:0] v[0:9];
    genvar j;
    generate for(j=0;j<10;j=j+1)begin: isolate
        assign v[j]=enabled && uses[j]?records[16*j+:10]-10'd1:10'd0;
    end endgenerate
    wire [7:0] trays;
    wire [2:0] spare;
    pack_plan packing(v[0][2:0],v[1][7:0],,trays,spare);
    wire [19:0] depth=v[2]==0?20'd1:{10'd0,v[2]};
    wire [19:0] crates=({12'd0,trays}+depth-20'd1)/depth;
    wire [19:0] spaces=crates*depth-trays;
    wire [19:0] grams=v[1]*v[3]+trays*v[4];
    wire [19:0] gross=grams+crates*v[5];
    wire [19:0] kilos=(gross+20'd999)/20'd1000;
    wire [19:0] serving=v[7]==0?20'd1:{10'd0,v[7]};
    wire [19:0] portion_count=v[6]/serving;
    wire [19:0] leftover=v[6]-portion_count*serving;
    wire [19:0] required=v[7]*v[8];
    wire [19:0] shortfall=required>v[6]?required-v[6]:0;
    wire [19:0] carton=v[9]==0?20'd1:{10'd0,v[9]};
    wire [19:0] buy=(shortfall+carton-20'd1)/carton;
    always @* begin
        result=0;
        if(enabled)case(tool)
          0:result={12'd0,trays,17'd0,spare};
          1:result={crates,spaces};
          2:result={grams,20'd0};
          3:result={crates,kilos};
          4:result={portion_count,leftover};
          5:result={buy,20'd0};
          default:result=0;
        endcase
    end
endmodule
