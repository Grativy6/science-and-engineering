// Fast path after the arithmetic firmware confirms a valid interval.
// The certificate is volatile protected state. It is held stable until reset.
// Only visible/held/word go to a recipient. No ROM or historical address pins.
module arithmetic_reader #(parameter integer BITS=33)(
    input wire clk,reset_n,bound,stop,request,confirm,
    input wire [3:0] code,owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,write_done,
    input wire [BITS-1:0] saved,offer,origin,
    input wire [7:0] width,rel, input wire [2:0] capacity,
    input wire [3:0] mode, input wire [2:0] p,q,
    input wire [8:0] x,y,input wire [7:0] start_trays,input wire [3:0] last,
    input wire [20:0] aa,bb,input wire [111:0] ranges,
    output wire write_enable,old_enabled,output wire [BITS-1:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word
);
    localparam [2:0] DRAIN=0,IDLE=1,REVIEW=2,SCAN=3,STORE=4,VERIFY=5,FAULT=6;
    reg [2:0] phase,index;
    reg [3:0] job;
    reg [BITS-1:0] snapshot,proposed;
    reg disagree,strobe,refused;
    reg [15:0] reply;
    wire awake=reset_n && !stop;
    wire [BITS-1:0] key=saved==0 ? offer:saved;
    wire [BITS-1:0] offset=key-origin;
    wire [7:0] last_base=8'd255-width;
    wire usable=bound && origin!=0 && key>=origin && offset<={{(BITS-8){1'b0}},last_base} &&
        capacity!=0 && rel<=width && width!=0 && mode<=8;
    wire legacy=usable && saved==0 && source_bound;
    wire live=usable && saved!=0;
    wire [7:0] base=offset[7:0],stock=base+rel;
    assign private_count=awake && live ? stock : 8'b0;
    assign private_capacity=awake && live ? capacity : 3'b0;
    assign old_enabled=awake && legacy && phase==IDLE && !request && !confirm && !strobe;

    wire reading=job<7,transfer=job==7,adding=job>=8 && job<=10;
    wire moving=adding || (job>=11 && job<=13);
    wire [3:0] amount=adding ? job-4'd7 : job-4'd10;
    wire [8:0] next_base=adding ? {1'b0,base}+{5'd0,amount} : {1'b0,base}-{5'd0,amount};
    wire fits=!next_base[8] && next_base+{1'b0,width}<=9'd255;
    wire enable=awake && phase==SCAN && reading && live && key==snapshot;
    wire ok;
    wire [15:0] raw_value;
    fruit_calc actual(stock,capacity,job[2:0],permit,allow_capacity,enable,ok,raw_value);
    wire permitted=key==snapshot && (transfer ? legacy && source_quiet :
        live && (reading ? ok : moving && allow_move));

    // Fixed field extraction from the volatile certificate. Each lane is the
    // two stock limits for a capacity, or the canonical empty interval.
    wire [6:0] address={index,4'd0};
    wire [7:0] l=ranges[address+:8],h=ranges[address+7'd8+:8];
    wire [2:0] k=index+3'd1;
    wire [15:0] low_word,high_word;
    fruit_calc lower(base+l,k,job[2:0],permit,allow_capacity,enable && l<=h,,low_word);
    fruit_calc upper(base+h,k,job[2:0],permit,allow_capacity,enable && l<=h,,high_word);
    wire differs=enable && l<=h && (low_word!=raw_value || high_word!=raw_value);

    function automatic integer trays(input integer n,input integer cap);
        trays=cap<=0 ? 0 : (n+cap-1)/cap;
    endfunction
    function automatic integer bill(input integer n,input integer cap);
        integer t;
        begin
            t=trays(n,cap);
            bill=(150*n+40*t+125*((t+1)/2)+999)/1000;
        end
    endfunction
    function automatic integer boundary(input [20:0] slopes,input integer j);
        integer level,length,value;
        begin
            value={29'b0,slopes[2:0]};
            for(level=1;level<=6;level=level+1)begin
                length={29'b0,slopes[3*level+:3]};
                value=value+(j<length?j:length);
            end
            boundary=value;
        end
    endfunction
    integer a,z,cs,u,v,j,t,c,i,xx,yy,wd,period,residue;
    reg share;
    always @* begin
        a={24'b0,base};wd={24'b0,width};u={29'b0,p};v={29'b0,q};
        xx={23'b0,x};yy={23'b0,y};cs={24'b0,start_trays};
        t=trays({24'b0,stock},{29'b0,capacity});c=(t+1)/2;z=t-cs;
        period=xx==0?1:xx;
        residue=(yy+period*256-a)%period;
        i=job==6?2*c-2:t-1;
        j=job==6?2*c:t;
        share=0;
        case(mode)
          1,2:share=job==3 ? mode==2 : !disagree && !differs;
          3,4,8:share=!disagree && !differs;
          5:share=job==3 && residue<u;
          6:begin
              a=a-((cs-1)*u+1+xx);
              share=(job==2||job==4)&&z>=0&&z<={28'd0,last}&&
                  a>=v*z-boundary(aa,z)&&a<=u*z+boundary(bb,z);
          end
          7:begin
              share=(job==2||job==4||job==6)&&c!=0&&
                a>=i*v+1-boundary(aa,i)&&a<=j*u-wd+boundary(bb,j);
              if(job==6 && bill(a,v-xx)!=bill(a+wd,u+yy))share=0;
          end
          default:share=0;
        endcase
    end
    assign write_enable=awake && phase==STORE && permitted && (transfer || fits);
    assign new_word=write_enable?proposed:0;
    assign visible=awake && strobe;
    assign held=visible && refused;
    assign word=visible && !refused ? reply : 16'd0;
    always @(posedge clk or negedge awake)begin
        if(!awake)begin
            phase<=DRAIN;index<=0;job<=15;snapshot<=0;proposed<=0;
            disagree<=0;strobe<=0;refused<=0;reply<=0;
        end else begin
            strobe<=0;refused<=0;reply<=0;
            case(phase)
              DRAIN:if(!request && !confirm && (legacy||live))phase<=IDLE;
              IDLE:begin
                if(confirm || !(legacy||live))phase<=DRAIN;
                else if(request)begin
                    if(code==7 ? (legacy&&source_quiet) : live&&code<=13)begin
                        job<=code; snapshot<=key; phase<=REVIEW;
                    end else phase<=DRAIN;
                end
              end
              REVIEW:begin
                if(!permitted || (confirm&&owner_code!=job))phase<=DRAIN;
                else if(confirm)begin
                    index<=0;disagree<=0;
                    proposed<=transfer ? snapshot : origin+{{(BITS-8){1'b0}},next_base[7:0]};
                    phase<=transfer?STORE:SCAN;
                end
              end
              SCAN:begin
                if(!permitted)phase<=DRAIN;
                else begin
                    disagree<=disagree||differs;
                    if(index<6)index<=index+3'd1;
                    else if(reading || !fits)begin
                        strobe<=1;refused<=!reading||!share;
                        reply<=reading&&share?raw_value:16'd0;
                        phase<=DRAIN;
                    end else phase<=STORE;
                end
              end
              STORE:begin
                if(!write_enable)phase<=DRAIN;
                else if(write_done)phase<=VERIFY;
              end
              VERIFY:begin
                if(!live || saved!=proposed)phase<=FAULT;
                else begin
                    if(transfer||allow_move)begin strobe<=1;reply<=16'd1;end
                    phase<=DRAIN;
                end
              end
              default:phase<=FAULT;
            endcase
        end
    end
endmodule
