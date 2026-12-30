// Independent milestone observer. Inputs abstract the raster at its
// frame events. The test supplies arbitrary controls on each rising edge.
module check(
    input wire clk, reset_n, begin_card, ready, last_pixel, unhealthy,
    input wire valid,present,refresh,button,cancel,response_done,output wire bad
);
    wire fill,scan,waiting,armed,release_key,allowed,failed;
    consent dut(.*);
    reg started,loaded,sent,seen,low,pressed,reply,dead;
    reg [2:0] ack;
    wire refused=cancel || unhealthy || (started&&!valid) || (present&&!sent) || (seen&&!present);
    always @(posedge clk)begin
        if(!reset_n)begin
            started<=0;loaded<=0;sent<=0;seen<=0;ack<=0;low<=0;
            pressed<=0;reply<=0;dead<=0;
        end else begin
            if(refused || (begin_card && !started && !valid))dead<=1;
            if(begin_card && valid)started<=1;
            if(started && ready)loaded<=1;
            if(loaded && last_pixel)sent<=1;
            if(sent && present)seen<=1;
            if(seen && refresh && ack<3)ack<=ack+1'b1;
            if(ack==3 && !button)low<=1;
            if(low && button)pressed<=1;
            if(pressed && response_done)reply<=1;
        end
    end
    wire history=started && loaded && sent && seen && ack==3 && low;
    assign bad=reset_n && (
        ((armed||release_key||allowed) && (!history || dead || refused)) ||
        (release_key && (!pressed || reply)) ||
        (allowed && !(pressed && reply)) ||
        (failed && (armed||release_key||allowed)));
endmodule
