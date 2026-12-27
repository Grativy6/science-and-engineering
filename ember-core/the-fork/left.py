"""Specialize the compact front, wide windows and invoice edge."""
from pathlib import Path


def front(s,sub):
    # As in Sunflower Step, the spare packets use their exact height.
    # Keep the compact alignment logic and its distinct power-of-two height.
    s=s[:s.index("        log_h=0;")]+"""        band_end=smaller(smaller(255,bound),w+7424/(limit>0?limit:1)-1);
"""+s[s.index("        trim="):]
    s=sub(s,"bound,log_h,band_end","bound,band_end")
    s=sub(s,"weight,height_bit","weight")
    s=sub(s,"item.last=log_h[3:0];","item.rows[61:53]=limit[8:0];")
    return sub(s,"13'((band_end-w+1)<<log_h)","13'((band_end-w+1)*limit)")


def compact_decode(s,sub):
    start=s.index("    wire [12:0] f=index")
    end=s.index("    wire [9:0] original",start)
    s=s[:start]+"""    wire [12:0] h={4'b0,packet.rows[61:53]};
    wire [12:0] spare_column=index/(h==0 ? 13'd1 : h);
    wire [12:0] f=band ? index-spare_column*h : index & ((13'd1<<packet.last)-1'b1);
    wire [12:0] w={5'b0,packet.width}+spare_column;
"""+s[end:]
    return s


def windows(s,sub):
    # At RANGE use the just-computed bounds. If the first row cannot
    # yet be grouped, the next edge starts one tray later.
    s=sub(s,"integer p,q,r,w,x,y,t,stop_t;","integer p,q,r,w,x,y,t,stop_t,stored_t,stored_end;")
    s=sub(s,"        anchor=(t-1)*p+1+x;","""        t=(state==RANGE)?lo_t:stored_t;
        stop_t=(state==RANGE)?hi_t:stored_end;
        anchor=(t-1)*p+1+x;""")
    s=sub(s,"!narrow && state==OUTPUT_ROW &&","!narrow && (state==OUTPUT_ROW || state==RANGE) &&")
    s=sub(s,"emit=run && state==OUTPUT_ROW;","emit=run && (state==OUTPUT_ROW || (state==RANGE && lo_t<=hi_t));")
    s=sub(s,"(state==OUTPUT_ROW && (t==stop_t || pack_wide));",
          "((state==OUTPUT_ROW || state==RANGE) && (t==stop_t || pack_wide));")
    s=sub(s,"x<=0;y<=0;t<=1;stop_t<=0;","x<=0;y<=0;stored_t<=1;stored_end<=0;")
    s=sub(s,"RANGE:begin t<=lo_t;stop_t<=hi_t;state<=OUTPUT_ROW;end",
          "RANGE:begin stored_t<=lo_t+1;stored_end<=hi_t;state<=OUTPUT_ROW;end")
    return sub(s,"OUTPUT_ROW:t<=t+1;","OUTPUT_ROW:stored_t<=t+1;")


def crates(s,sub):
    # One invoice evaluator. Feed it the first base immediately on
    # the bounds edge, then use its existing register on later edges.
    s=sub(s,"integer j,odd_wall","integer evaluated_base,j,odd_wall")
    s=sub(s,"        light=150*base+205*t-(base<=","""        evaluated_base=state==BILL?base:bottom;
        light=150*evaluated_base+205*t-(evaluated_base<=""")
    s=sub(s,"heavy=150*(base+w)+205*t-(base+w<=",
          "heavy=150*(evaluated_base+w)+205*t-(evaluated_base+w<=")
    s=sub(s,"advance=common || (last_count && !visit);",
          "advance=common || (last_count && (!visit || paid || bottom==top));")
    s=sub(s,"last_count && (witness || cheap);","last_count && (witness || cheap || (visit && paid));")
    s=sub(s,"if(visit)begin base<=bottom;state<=BILL;end",
          "if(visit && !paid && bottom<top)begin base<=bottom+1;state<=BILL;end")
    return sub(s,"witness<=witness || cheap;","witness<=witness || cheap || (visit && paid);")
