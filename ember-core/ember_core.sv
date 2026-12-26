// Eight 32-bit registers, r0 fixed at zero. Separate program and data ports.
// One instruction per clock on ideal combinational reads. Synchronous writes.
// This is a teaching ISA, not a RISC-V implementation.
module ember_core(
    input wire clk,reset_n,
    output reg [7:0] pc, input wire [15:0] instruction,
    output wire [8:0] address, input wire [31:0] load_data,
    output wire write_en, output wire [31:0] store_data,
    output reg halted,trap,output wire [31:0] accumulator
);
    reg [31:0] r[0:7];
    wire [3:0] op=instruction[15:12];
    wire [2:0] d=instruction[11:9],a=instruction[8:6],b=instruction[5:3];
    wire [31:0] imm={{26{instruction[5]}},instruction[5:0]};
    wire [31:0] va=r[a],vb=r[b],vd=r[d];
    wire [31:0] effective=va+imm;
    assign address=effective[8:0];
    assign store_data=vd;
    assign accumulator=r[4];
    wire out_of_bounds=|effective[31:9];
    assign write_en=reset_n&&!halted&&op==3&&!out_of_bounds;
    wire [31:0] math_data;
    wire math_fault;
    ember_math alu(op==6?2'd0:op==7?2'd1:2'd2,va,vb,vd,math_data,math_fault);
    integer i;
    always @(posedge clk)begin
        if(!reset_n)begin
            pc<=0;halted<=0;trap<=0;
            for(i=0;i<8;i=i+1)r[i]<=0;
        end else if(!halted)begin
            pc<=pc+1'b1;
            case(op)
                0:begin halted<=1;pc<=pc;end
                1:if(d!=0)r[d]<={23'b0,instruction[8:0]};
                2,3:if(out_of_bounds)begin trap<=1;halted<=1;pc<=pc;end
                    else if(op==2 && d!=0)r[d]<=load_data;
                4:if(d!=0)r[d]<=va+imm;
                5:if(vd!=va)pc<=pc+8'd1+imm[7:0];
                6,7,8:if(math_fault)begin trap<=1;halted<=1;pc<=pc;end
                      else if(d!=0)r[d]<=math_data;
                default:begin trap<=1;halted<=1;pc<=pc;end
            endcase
        end
    end
endmodule
