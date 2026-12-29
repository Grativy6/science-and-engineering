// Fixed calendar. All 32 pairs of source digits and both participation
// patterns range freely. The reference looks for agreement of whole-frame
// rosters and direct equality on each simultaneously occupied slot.
module check_frame(
  input wire clk,l_present,r_present,input wire [3:0] left,right,
  output wire bad,real_one,last_conflict,relay,empty
);
  reg [5:0] t=0;
  wire clear=(t==0),sample=t>0 && t<=32;
  wire [3:0] heard;
  wire done,ordinary,balanced,legal,different,changed,same_fixed,same_complete;
  desk dut(.*);
  reg [1:0] first;
  reg moves,unequal,had_zero,had_one;
  wire [1:0] pair={l_present,r_present};
  wire [3:0] datum=pair==0 ? 15 : pair==1 ? right : pair==2 ? left : left&right;
  always @(posedge clk)begin
    t<=t+1;
    if(clear)begin moves<=0;unequal<=0;had_zero<=0;had_one<=0;end
    else if(sample)begin
        if(t==1)first<=pair;
        else if(pair!=first)moves<=1;
        if(pair==3 && left!=right)unequal<=1;
        if(datum!=0)had_one<=1;
        if(datum!=15)had_zero<=1;
    end
  end
  wire valid=had_one && had_zero;
  assign bad=t>0 && (done!=(t==33) || (sample && heard!=datum) ||
              different!=unequal || changed!=moves ||
              ordinary!=(t==33 && valid) ||
              same_fixed!=(t==33 && valid && !unequal) ||
              same_complete!=(t==33 && valid && !moves && !unequal));
  assign real_one=t==33 && same_complete && first==1;
  assign relay=t==33 && valid && moves && !unequal && same_fixed && !same_complete;
  assign last_conflict=t==32 && !moves && first==3 && !unequal && pair==3 && left!=right;
  assign empty=t==33 && !moves && first==0 && !ordinary;
endmodule
