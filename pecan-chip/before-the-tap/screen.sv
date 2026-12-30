// Dedicated 192 x 128 one-bit raster. No host address or text input.
// Only the CPU can write the card. The final sampled pixel is checked too.
module screen(
    input wire clk,reset_n,fill,scan,
    input wire char_out,hash_out,seal_out,input wire [7:0] tx_byte,
    input wire sense_valid,sense_pixel,
    output wire frame_ready,last_pixel,pixel,bad,
    output wire [255:0] challenge
);
    reg [6:0] card[0:511];
    reg [4:0] font[0:1023];
    initial $readmemh("font.hex",font);
    reg [9:0] letters;
    reg [5:0] bytes;
    reg [255:0] hash_value;
    reg [2:0] dot;
    reg [4:0] col;
    reg [6:0] y;
    // Rows two and three carry the 16-character action in double size.
    // Every byte hidden behind it is required to be blank.
    wire big=y[6:4]==1;
    wire reverse=y>=39 && y<48;
    wire [3:0] dx={1'b0,dot}+(col[0]?4'd6:4'd0);
    wire [2:0] xdot=big?dx[3:1]:dot;
    wire [6:0] glyph=card[big?{5'd4,col[4:1]}:{y[6:3],col}];
    wire [4:0] line=font[{glyph,big?y[3:1]:y[2:0]}];
    wire hidden=letters>=80 && letters<128 && tx_byte!=32;
    wire printable=tx_byte==32 || tx_byte==45 || tx_byte==46 || tx_byte==47 ||
                   (tx_byte>=48 && tx_byte<=58) || (tx_byte>=65 && tx_byte<=90);
    assign pixel=scan && (reverse ^ (xdot<5 && line[4-xdot]));
    assign last_pixel=scan && dot==5 && col==31 && y==127;
    assign frame_ready=fill && seal_out && letters==512 && bytes==32;
    assign challenge=hash_value;
    assign bad=(char_out && (!fill || hidden || !printable || letters>=512 || bytes!=0)) ||
               (hash_out && (!fill || letters!=512 || bytes>=32)) ||
               (seal_out && !frame_ready) ||
               (scan && (!sense_valid || sense_pixel!=pixel));
    always @(posedge clk)begin
        if(!reset_n)begin
            letters<=0;bytes<=0;hash_value<=0;dot<=0;col<=0;y<=0;
        end else if(fill)begin
            if(char_out && letters<512)begin
                card[letters[8:0]]<=tx_byte[6:0];letters<=letters+1'b1;
            end
            if(hash_out && bytes<32)begin
                hash_value<={hash_value[247:0],tx_byte};bytes<=bytes+1'b1;
            end
        end else if(scan)begin
            if(dot!=5)dot<=dot+1'b1;
            else begin
                dot<=0;col<=col+1'b1;
                if(col==31)y<=y+1'b1;
            end
        end
    end
endmodule
