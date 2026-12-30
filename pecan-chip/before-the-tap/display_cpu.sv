// Single-cycle teaching core for this freestanding RV32IM-subset ROM.
// No compressed words, division, privileged mode, interrupts or instruction
// fetch from RAM. Independent read paths model zero-wait on-chip memories.
module display_cpu(
    input wire resume_key, output reg paused,
    output wire char_out,hash_out,seal_out,output wire [7:0] tx_byte,
    input wire clk,reset_n,start,
    input wire provision,mail_write,input wire [6:0] lane,input wire [31:0] payload,
    output reg running,done,trap,output reg [31:0] result,
    output wire [31:0] issued_at,sign_count, output reg [31:0] ticks,
    output reg [31:0] low_sp
);
    reg [31:0] rom[0:8191],stack[0:4095],trusted[0:127],mail[0:127],r[0:31];
    initial $readmemh("firmware.hex",rom);
    reg [31:0] pc;
    assign issued_at=trusted[76];
    assign sign_count={mail[52][15:8],mail[52][23:16],mail[52][31:24],mail[53][7:0]};
    wire [31:0] ins=rom[pc[14:2]];
    wire [6:0] op=ins[6:0],f7=ins[31:25];
    wire [2:0] f=ins[14:12];
    wire [4:0] rd=ins[11:7];
    wire [31:0] a=r[ins[19:15]],b=r[ins[24:20]];
    wire [31:0] imm={{20{ins[31]}},ins[31:20]};
    wire [31:0] si={{20{ins[31]}},ins[31:25],ins[11:7]};
    wire [31:0] bi={{19{ins[31]}},ins[31],ins[7],ins[30:25],ins[11:8],1'b0};
    wire [31:0] ji={{11{ins[31]}},ins[31],ins[19:12],ins[20],ins[30:21],1'b0};
    wire [31:0] u={ins[31:12],12'b0};
    wire [31:0] rhs=op==7'h13 ? imm : b;
    wire [63:0] product=a*b;
    wire [31:0] addr=a+(op==7'h23 ? si : imm);
    wire stack_sel=addr[31:14]==18'd4;
    wire io_sel=addr==32'h40000;
    wire read_ok=addr[31:15]==0 || stack_sel || addr[31:9]==23'h100 || addr[31:9]==23'h180;
    wire [31:0] raw=addr[31:15]==0 ? rom[addr[14:2]] : stack_sel ? stack[addr[13:2]] :
                    addr[16] ? mail[addr[8:2]] : trusted[addr[8:2]];
    wire [4:0] offset={addr[1:0],3'b0};
    wire [31:0] shifted=raw >> offset;
    reg [31:0] next_pc,data,mask;
    reg wr,bad,store,finish,taken;
    always @* begin
        next_pc=pc+4;data=0;mask=0;wr=0;bad=0;store=0;finish=0;taken=0;
        case(op)
          7'h37:begin wr=1;data=u;end
          7'h17:begin wr=1;data=pc+u;end
          7'h6f:begin wr=1;data=pc+4;next_pc=pc+ji;end
          7'h67:begin wr=1;data=pc+4;next_pc=(a+imm)&32'hfffffffe;bad=f!=0;end
          7'h63:begin
            case(f)
              0:taken=a==b;
              1:taken=a!=b;
              4:taken=$signed(a)<$signed(b);
              5:taken=$signed(a)>=$signed(b);
              6:taken=a<b;
              7:taken=a>=b;
              default:bad=1;
            endcase
            if(taken)next_pc=pc+bi;
          end
          7'h13,7'h33:begin
            wr=1;
            if(op==7'h33 && f7==1)begin
                case(f)
                    0:data=product[31:0];
                    3:data=product[63:32];
                    default:bad=1;
                endcase
            end else begin
              if(op==7'h33 && f7!=0 && !(f7==32 && (f==0 || f==5)))bad=1;
              case(f)
                0:data=(op==7'h33 && ins[30])?a-rhs:a+rhs;
                1:begin data=a<<rhs[4:0];if(f7!=0)bad=1;end
                2:data={31'd0,$signed(a)<$signed(rhs)};
                3:data={31'd0,a<rhs};
                4:data=a^rhs;
                5:begin
                    if(ins[30])data=$signed(a)>>>rhs[4:0];else data=a>>rhs[4:0];
                    if(f7!=0 && f7!=32)bad=1;
                end
                6:data=a|rhs;
                7:data=a&rhs;
              endcase
            end
          end
          7'h03:begin
            wr=1;bad=!read_ok;
            case(f)
              0:data={{24{shifted[7]}},shifted[7:0]};
              1:begin data={{16{shifted[15]}},shifted[15:0]};if(addr[0])bad=1;end
              2:begin data=raw;if(|addr[1:0])bad=1;end
              4:data={24'd0,shifted[7:0]};
              5:begin data={16'd0,shifted[15:0]};if(addr[0])bad=1;end
              default:bad=1;
            endcase
          end
          7'h23:begin
            if(io_sel && f==2)finish=1;
            else if(f==2 && (addr==32'h40004 || addr==32'h40008 || addr==32'h4000c)) store=0;
            else begin
              store=1;bad=!stack_sel;
              case(f)
                0:mask=32'hff<<offset;
                1:begin mask=32'hffff<<offset;if(addr[0])bad=1;end
                2:begin mask=32'hffffffff;if(|addr[1:0])bad=1;end
                default:bad=1;
              endcase
            end
          end
          default:bad=1;
        endcase
    end
    wire io_commit=running && !paused && !bad && !(|pc[1:0]) && !(|pc[31:15]) && ticks!=60000000 &&
                   op==7'h23 && f==2;
    assign char_out=io_commit && addr==32'h40004;
    assign hash_out=io_commit && addr==32'h40008;
    assign seal_out=io_commit && addr==32'h4000c;
    assign tx_byte=b[7:0];
    integer j;
    always @(posedge clk)begin
        if(!reset_n)begin
            paused<=0;pc<=0;done<=0;running<=0;result<=0;trap<=0;ticks<=0;low_sp<=32'h14000;
            for(j=0;j<32;j=j+1)r[j]<=0;
        end else if(!done && !running)begin
            if(provision)trusted[lane]<=payload;

            if(start)running<=1;
        end else if(paused)begin
            if(mail_write)mail[lane]<=payload;
            if(resume_key)paused<=0;
        end else if(running)begin
            ticks<=ticks+1'b1;
            if(bad || |pc[1:0] || |pc[31:15] || ticks==32'd60000000)begin
                running<=0;trap<=1;done<=1;result<=0;
            end else if(finish)begin
                result<=b;done<=1;running<=0;
            end else begin
                if(seal_out)paused<=1;
                pc<=next_pc;
                if(wr && rd!=0)r[rd]<=data;
                if(wr && rd==2 && data<low_sp)low_sp<=data;
                if(store)stack[addr[13:2]]<=(raw & ~mask)|((b<<offset)&mask);
            end
        end
    end
endmodule
