"""Collapse the general narrow axis without applying compact eligibility."""
def windows(s,sub):
    # The old general wide descriptor and its reserved address space survive.
    s=s[:s.index("    integer d,ar,br")]+"""    integer d,ar,br,b0,first,last,offsets,total;
    reg second,eligible;
    always @* begin
        d=q-p;ar={29'd0,a[r*3+:3]};br={29'd0,b[r*3+:3]};
        b0={29'd0,b[2:0]};
        eligible=(ar+br>=d*r && ar+br<d*(r+1));
        first={29'd0,a[5:3]};
        last=first==0?0:d;
        offsets=last-first+1;
        item='0;item.possible=1;item.p=p[2:0];item.q=q[2:0];
        item.a=a;item.b=b;
        if(narrow)begin
            // The two axes use the same path list. Each candidate
            // reserves all (w+1)*(d+1) possible owners.
            emit=run && state==FAMILY && second;
            item.kind=11;item.width=w[7:0];
            item.x=first[8:0];item.y=last[8:0];
            item.rows[52:40]=13'(64<<w);
            item.rows[32:0]=33'(total*offsets*(w+1)*(d+1)*(256-w));
        end else begin
            emit=run && state==FAMILY && eligible;
            item.kind=6;item.last=r[3:0];item.span=9'd256;
            item.slots=11'((p+q)*(d+1)/2);
        end
    end
    assign section=narrow?4'd7:4'd6;
    assign finished=state==DONE;
    always @(posedge clk)begin
        if(!reset_n || !run)begin
            state<=FAMILY;narrow<=0;p<=1;q<=2;r<=0;w<=1;
            a<=0;b<=0;total<=0;second<=0;
        end else if(state==DONE)state<=DONE;
        else if(narrow && !second)begin
            total<=total+offsets;
            if(sa[36])begin a<=0;second<=1;end
            else a<=sa[35:0];
        end else if(!narrow && !sb[36])b<=sb[35:0];
        else if(!narrow && b0+1<p)b<=flat_seq(r,b0+1);
        else if(!sa[36])begin a<=sa[35:0];b<=0;end
        else begin
            a<=0;b<=0;total<=0;second<=0;
            if(!narrow && (r+1)*d<=p+q-2)r<=r+1;
            else if(!narrow)begin narrow<=1;w<=1;end
            else if(w<6)w<=w+1;
            else if(p==6 && q==7)state<=DONE;
            else begin
                if(q==7)begin p<=p+1;q<=p+2;end else q<=q+1;
                r<=0;narrow<=0;
            end
        end
    end
endmodule
"""
    s=sub(s,"integer p,q,r,w,x,y,t,stop_t;","integer p,q,r,w;")
    s=sub(s,"    integer u[1:7],v[1:7];","")
    return s[:s.index("    function automatic integer top2")]+s[s.index("    wire [36:0] sa="):]


def general_decode(s,sub,shape):
    # The repeated-first-increment restriction belongs only to compact.
    i=shape.index("        bb1=")
    j=shape.index("        ax=",i)
    shape=shape[:i]+"""        bb1=bb0==0?0:{29'd0,packet.q}-{29'd0,packet.p};
"""+shape[j:]
    shape=shape.replace("ax,ay,vmax,hindex,candidate","ax,ay")
    s=sub(s,"packet.kind==12 || packet.kind==15","packet.kind==11 || packet.kind==12 || packet.kind==15")
    s=sub(s,"    wire band=",shape+"\n    wire band=")
    s=sub(s,"        if(packet.kind==13)begin","""        if(packet.kind==11)begin
            result=packet;result.kind=7;result.b=shape;
            result.rows='0;result.x=ax[8:0];result.y=ay[8:0];
            result.span=9'd256-{1'b0,packet.width};
            result.slots=11'(({24'd0,packet.width}+1)*(q-p+1));
            valid=index<length && legal_shape && ax>={23'd0,packet.x} &&
                  ax<={23'd0,packet.y} && ay>=bb0 && ay<=bb1;
        end else if(packet.kind==13)begin""")
    return s
