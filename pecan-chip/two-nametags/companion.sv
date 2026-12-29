// Two Nametags. Reset-only reader for the 16-byte identification page.
// One read, no array writes. UIO7 and UIO6 are open drain during that
// transaction only. The test fixture isolates the normal payload bus.
// Start with a deselected rising edge, keep ui[0] stable through reset.
module serial_name(
    input wire clk,sel,scl,sda,
    output reg low_scl,low_sda,output wire bit_valid,done,output reg failed
);
    // Words 10..15 carry Start, B0, 00, 00, repeated Start, B1.
    // 16..31 are the data bytes. Wrap to 0 for Stop, 1 for Done.
    reg [4:0] word;
    reg [3:0] b;
    reg [1:0] part;
    wire start=word==10 || word==14;
    wire address=word==11 || word==15;
    wire stop=word==0;
    wire high=address && (b==0 || b==2 || b==3 || (word==15 && b==7));
    wire more=word[4] && word!=31 && b[3];
    wire device_ack=!word[4] && b[3];
    assign done=word==1;
    assign bit_valid=sel && part==3 && scl && word[4] && !b[3];
    always @(posedge clk)begin
        if(!sel)begin
            word<=10;b<=0;part<=0;low_scl<=0;low_sda<=0;failed<=0;
        end else if(!done)begin
            if(part!=3 || scl)part<=part+1'b1;
            case(part)
                0:low_scl<=word!=10;
                1:low_sda<=(!word[4] && !start && !high && !b[3]) || more;
                2:low_scl<=0;
                3:if(scl)begin
                    if(start)low_sda<=1;
                    if(stop)low_sda<=0;
                    if(start || stop || b[3])begin
                        b<=0;word<=word+1'b1;
                        if(device_ack && sda)begin failed<=1;word<=0;end
                    end else b<=b+1'b1;
                end
            endcase
        end
    end
endmodule

module tt_um_pecan_badge(
    input wire [7:0] ui_in,output wire [7:0] uo_out,
    input wire [7:0] uio_in,output wire [7:0] uio_out,uio_oe,
    input wire ena,clk,rst_n
);
    wire [7:0] state_byte,normal_en,normal_out;
    tt_um_pecan_ember chip(.uo_out(state_byte),.uio_oe(normal_en),.uio_out(normal_out),.*);
    wire sel=ena && !rst_n && ui_in[7];
    wire low_scl,low_sda,bit_valid,done,failed;
    serial_name tag(clk,sel,uio_in[7],uio_in[6],low_scl,low_sda,bit_valid,done,failed);
    assign uio_oe=sel ? {low_scl,low_sda,6'b0} : normal_en;
    assign uio_out=sel ? 8'h00 : normal_out;
    assign uo_out=sel ? {4'b0,failed,done,bit_valid,uio_in[6]} : state_byte;
endmodule
