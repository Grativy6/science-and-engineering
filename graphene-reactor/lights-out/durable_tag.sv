// Lights Out. Simulated nonvolatile controller, not an NVM cell.
// Image = {valid, X, Y}. The storage front end decodes each independent
// byte as 1 exactly for 00, presents a stable read image, and performs
// one masked write at a time. Successful completion publishes an updated
// read image. Reset must quiesce the port before clocked work resumes.
module receipt_step(
    input wire [2:0] image,
    input wire [1:0] goal,       // turn, verdict (1=M)
    output wire [1:0] record,
    output wire [2:0] mask,      // one-hot, zero means matching readback
    output wire [2:0] target
);
    assign record={image[1]^image[0],image[1]};
    assign target={1'b1,goal[0],goal[1]^goal[0]};
    wire [2:0] diff=target^image;
    // Change a hidden payload first. Publish a virgin cell last.
    assign mask=diff[1]?3'b010:diff[0]?3'b001:diff[2]?3'b100:3'b000;
endmodule

// One paired, in-order link. Sender holds an offer until current ACK.
// Channel faults may discard a full frame, never mutate or delay one.
// All valid and data lines are qualified at the rising edge. The memory
// adapters sample a request once, stall as needed and expose new data
// before accepting a next write. A cut can lose either adapter first.
module durable_link #(
    parameter [3:0] SOURCE = 4'd9,
    parameter [3:0] EXPECTED = 4'd9
)(
    input wire clk, tx_n, rx_n,
    input wire submit, middle,
    output wire ready, offering,
    output wire [5:0] frame,
    input wire pass_frame, pass_ack,
    output wire replying,
    input wire [2:0] tx_image, rx_image,
    output wire [2:0] tx_mask, tx_target, rx_mask, rx_target
);
    localparam [1:0] BOOT=0, IDLE=1, WRITING=2, LINK=3;
    reg [1:0] tx, rx, tx_goal, rx_goal;
    wire [1:0] stored_tx, stored_rx;
    wire [2:0] sm,rm;
    receipt_step source_store(tx_image,tx_goal,stored_tx,sm,tx_target);
    receipt_step sink_store(rx_image,rx_goal,stored_rx,rm,rx_target);
    assign ready=tx_n && tx==IDLE;
    assign offering=tx_n && tx==LINK && tx_image[2];
    assign frame={SOURCE,stored_tx};
    assign replying=rx_n && rx==LINK && rx_image[2];
    assign tx_mask=(tx_n && tx==WRITING)?sm:0;
    assign rx_mask=(rx_n && rx==WRITING)?rm:0;

    always @(posedge clk or negedge tx_n) begin
        if(!tx_n) begin tx<=BOOT;tx_goal<=0;end
        else case(tx)
            BOOT: tx<=tx_image[2]?LINK:IDLE;
            IDLE: if(submit) begin
                tx_goal<={tx_image[2]?~stored_tx[1]:1'b1,middle};
                tx<=WRITING;
            end
            WRITING: if(sm==0) tx<=LINK;
            LINK: if(replying && pass_ack && frame=={EXPECTED,stored_rx})
                tx<=IDLE;
        endcase
    end
    always @(posedge clk or negedge rx_n) begin
        if(!rx_n) begin rx<=BOOT;rx_goal<=0;end
        else case(rx)
            BOOT: rx<=IDLE;
            IDLE: if(offering && pass_frame && frame[5:2]==EXPECTED) begin
                if(rx_image[2] && stored_rx==frame[1:0]) rx<=LINK;
                else if(rx_image[2]?stored_rx[1]!=frame[1]:frame[1]) begin
                    rx_goal<=frame[1:0];rx<=WRITING;
                end
            end
            WRITING: if(rm==0) rx<=LINK;
            LINK: rx<=IDLE;
        endcase
    end
endmodule
