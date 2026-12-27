`include "format.svh"
// Only the 33-bit code assigns a fixed stride to every tray description,
// including holes. The number of original blocks here is independent of ID.
module bundle_count #(parameter integer BITS=33)(
    input wake_block_t item,output reg [12:0] repeats
);
    integer p,q,d,ar,br,a1,b1,nx,ny,nt;
    always @* begin
        p={29'd0,item.p};q={29'd0,item.q};d=q-p;
        ar={29'd0,item.a[3*item.last+:3]};br={29'd0,item.b[3*item.last+:3]};
        a1={29'd0,item.a[5:3]};b1={29'd0,item.b[5:3]};
        nx=1;ny=1;nt=1;
        if(BITS==33 && item.kind==6)begin
            nx=p-br;ny=q-ar;nt=(254+q)/(q>0?q:1);
        end else if(BITS==33 && item.kind==7)begin
            nx=a1==0?1:d-a1+1;ny=b1==0?1:d-b1+1;
        end
        repeats=13'(nx*ny*nt);
    end
endmodule

// A single bounded divmod stage used three times in order. First separate
// the owner slot. Next recover t. Finally separate x and y. The circuit
// consumes three ticks for every word on the general build, even non-trays.
module unpack_stage(
    input wake_block_t src,input wire [1:0] part,input wire [32:0] ordinal,
    output wake_block_t dst,output reg [32:0] rest,output reg [10:0] owner
);
    integer p,q,a1,b1,ar,ny,nt,den,m,n,x,y,t,leftmost,rightmost;
    always @* begin
        p={29'd0,src.p};q={29'd0,src.q};
        a1={29'd0,src.a[5:3]};b1={29'd0,src.b[5:3]};
        ar={29'd0,src.a[3*src.last+:3]};
        ny=src.kind==6?q-ar:(b1==0?1:q-p-b1+1);
        nt=src.kind==6?(254+q)/(q>0?q:1):1;
        den=part==0?{21'd0,src.slots}:part==1?nt:ny;
        if(den<=0)den=1;
        // At most 5,376 copies of at most 49 slots fit in 19 bits.
        n={13'd0,ordinal[18:0]};m=n/den;
        x=m;y=n-m*den;t={24'd0,src.trays};
        leftmost=(t-1)*p+1+x;rightmost=t*q-y;
        dst=src;rest=0;owner=ordinal[10:0];
        if(src.kind==6 || src.kind==7)begin
            rest={1'b0,m[31:0]};
            if(part==0)owner=y[10:0];
            else if(part==1)dst.trays=src.kind==6?8'(y+1):0;
            else if(src.kind==7)begin
                dst.x=9'(a1+x);dst.y=9'(b1+y);
            end else begin
                dst.x=x[8:0];dst.y=y[8:0];
                dst.width=8'(rightmost-leftmost);
                dst.possible=rightmost<=255 && rightmost-leftmost>=7;
            end
        end
    end
endmodule
