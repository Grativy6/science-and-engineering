// The approval controller accepts a synchronous reader_step. The free
// running island clock owns both the watchdog and the final lamp register.
// The alarm cannot supply a positive decision. The grant write interface
// is separately qualified by reader_step in the top-level wrapper.
// KIND 1: stop the timer when the reader pauses.
// KIND 2: hold the level while the reader pauses.
// KIND 3: forget a supervisor reset and restore the old window.
// KIND 4: turn a transient stop into a second high by masking externally.
module last_edge #(parameter integer KIND=0,WIDTH=5)(
    input wire clk,reader_step,run,ref_ok,confirm,decision,
    input wire [5:0] selected,input wire healthy_a,healthy_b,
    output wire [WIDTH-1:0] remaining,output wire [5:0] lamp
);
    wire reset_timer=run && (KIND==3 || ref_ok);
    reg [WIDTH-1:0] left;
    assign remaining=left;
    always @(posedge clk or negedge reset_timer)begin
        if(!reset_timer)left<=0;
        else if(reader_step && confirm)left<={WIDTH{1'b1}};
        else if(left!=0 && (KIND!=1 || reader_step))left<=left-1'b1;
    end
    wire release_edge=reader_step && decision && |left && ref_ok;
    wire keep_a=run && ref_ok && (KIND==4 || healthy_a);
    wire keep_b=run && ref_ok && (KIND==4 || healthy_b);
    reg a,b;
    always @(posedge clk or negedge keep_a)begin
        if(!keep_a)a<=0;
        else if(KIND!=2 || reader_step)a<=release_edge && selected==1;
    end
    always @(posedge clk or negedge keep_b)begin
        if(!keep_b)b<=0;
        else if(KIND!=2 || reader_step)b<=release_edge && selected==8;
    end
    assign lamp={2'b0,b && (KIND!=4 || healthy_b),2'b0,a && (KIND!=4 || healthy_a)};
endmodule
