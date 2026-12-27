// The trusted compiler supplies valid words. Expanding is combinational.
// Protected records carry 56 bits. All wider signals are temporary wires.
module expand56(input wire [55:0] packed_word,output reg [127:0] expanded);
    function automatic integer high_digit(input integer value);
        high_digit=value>=21 ? 6 : value>=15 ? 5 : value>=10 ? 4 :
                   value>=6 ? 3 : value>=3 ? 2 : value>=1 ? 1 : 0;
    endfunction
    integer low[0:6],high[0:6];
    integer i,k,base,mn,entry,lo,hi,t,width,grams;
    reg uniform;
    always @* begin
        base={24'd0,packed_word[7:0]};
        width={24'd0,packed_word[29:22]};
        grams={16'd0,packed_word[37:22]};
        mn=256; uniform=1; t=0; lo=0; hi=0; entry=0;
        for(i=0;i<7;i=i+1)begin
            k=i+1; low[i]=255; high[i]=0;
            if(packed_word[19])begin
                uniform=packed_word[55];
                entry={27'd0,packed_word[20+5*i+:5]};
                if(entry<28)begin
                    high[i]=high_digit(entry);
                    low[i]=entry-(high[i]*(high[i]+1))/2;
                end
            end else case(packed_word[21:20])
              0:begin
                  // No possible tray or mass consensus. Expand to a superset
                  // with identical capacity set, bounds and spare-place test.
                  uniform=packed_word[51];
                  entry={29'd0,packed_word[30+3*i+:3]};
                  if(entry!=7)begin
                      low[i]=uniform ? entry : 0;
                      high[i]=uniform ? entry+k*((width-entry)/k) : width;
                  end
              end
              1:begin
                  t={24'd0,packed_word[29:22]};
                  case(i)
                    0:entry={31'd0,packed_word[30]};
                    1:entry={30'd0,packed_word[32:31]};
                    2:entry={29'd0,packed_word[35:33]};
                    3:entry={28'd0,packed_word[39:36]};
                    4:entry={28'd0,packed_word[43:40]};
                    5:entry={27'd0,packed_word[48:44]};
                    default:entry={27'd0,packed_word[53:49]};
                  endcase
                  if(entry!=0)begin
                      hi=high_digit(entry-1);
                      lo=entry-1-(hi*(hi+1))/2;
                      low[i]=t*k-hi; high[i]=t*k-lo;
                      if(lo!=hi)uniform=0;
                  end
              end
              2:if(packed_word[38+i])begin
                  t=(grams+150*k+39)/(150*k+40);
                  low[i]=(grams-40*t)/150;high[i]=low[i];
              end
              default:begin low[i]=255;high[i]=0;end
            endcase
            if(low[i]<=high[i] && low[i]<mn)mn=low[i];
        end
        expanded=0;
        if(packed_word!=0)begin
            expanded[127:112]={4'd9,packed_word[18:16],packed_word[15:8],uniform};
            for(i=0;i<7;i=i+1)begin
                lo=low[i]-mn+base;hi=high[i]-mn+base;
                expanded[16*i+:16]=low[i]>high[i] ? 16'h00ff : {hi[7:0],lo[7:0]};
            end
        end
    end
endmodule

module reader56(
    input wire clk,reset_n,stop,bound,
    input wire request,input wire [3:0] code,
    input wire confirm,input wire [3:0] owner_code,
    input wire [5:0] permit,input wire allow_capacity,allow_move,
    input wire source_quiet,source_bound,
    input wire [55:0] offer,saved,input wire write_done,
    output wire old_enabled,write_enable,output wire [55:0] new_word,
    output wire [7:0] private_count,output wire [2:0] private_capacity,
    output wire visible,held,output wire [15:0] word
);
    wire [127:0] current,source,requested;
    expand56 current_map(saved,current);
    expand56 source_map(offer,source);
    wire [7:0] next_stock=requested[120:113];
    wire [7:0] next_base=saved[7:0]+next_stock-saved[15:8];
    assign new_word=!write_enable ? 56'd0 : saved==0 ? offer :
                    {saved[55:16],next_stock,next_base};
    listener original(
        .clk(clk),.reset_n(reset_n),.stop(stop),.bound(bound),
        .request(request),.code(code),.confirm(confirm),.owner_code(owner_code),
        .permit(permit),.allow_capacity(allow_capacity),.allow_move(allow_move),
        .source_quiet(source_quiet),.source_bound(source_bound),.offer(source),
        .saved(current),.write_done(write_done),.old_enabled(old_enabled),
        .write_enable(write_enable),.new_word(requested),.private_count(private_count),
        .private_capacity(private_capacity),.visible(visible),.held(held),.word(word));
endmodule
