// A local continuity monitor. A high line is permission to keep checking.
// The panel has one trusted arm opportunity when the card is acknowledged.
// A lost contact clears its state between clock edges. Recovery cannot set
// it again without a new arm. No combinational display command drives reset.
//
// 0 both taps, self-retained A/B reference   1 previous reader
// 2 after slow reports                      3 sample an unheld live level
// 4 electrical only                         5 optical only
// 6 total light count                       7 one bit, stable reference
// 8 direct level to the existing continuous clear on the receiver
module gap_panel #(parameter integer MODE=0)(
 input wire clk,run,supply,arm,reference_b,
 input wire [5:0] requested,drive_tap,pickup,report_p,report_l,report_r,
 output wire send
);
    wire up=run && supply;
    wire [5:0] e=MODE==2 ? report_p : MODE==5 ? pickup : drive_tap;
    wire [5:0] o=MODE==2 ? report_l : MODE==4 ? drive_tap : pickup;
    wire a_ok=up && e==1 && o==1 && (MODE!=2 || report_r==1);
    wire b_ok=up && e==8 && o==8 && (MODE!=2 || report_r==8);
    wire [5:0] ref_word=reference_b?8:1;
    wire scalar=up && |pickup && ((pickup & (pickup-1'b1))==0);
    wire comparison=reference_b?b_ok:a_ok;
    generate
      if(MODE==1)begin: previous
        assign send=1'b1;
      end else if(MODE==3 || MODE==8)begin: direct
        assign send=comparison;
      end else if(MODE==6 || MODE==7)begin: single
        wire keep=MODE==6?scalar:comparison;
        reg intact;
        always @(posedge clk or negedge keep)
            if(!keep)intact<=0;
            else if(arm)intact<=requested==ref_word;
        assign send=intact;
      end else begin: addressed
        reg a,b;
        always @(posedge clk or negedge a_ok)
            if(!a_ok)a<=0;
            else if(arm)a<=requested==1;
        always @(posedge clk or negedge b_ok)
            if(!b_ok)b<=0;
            else if(arm)b<=requested==8;
        // 00 and 11 both refuse. Only a valid A or B can hold the line.
        assign send=a^b;
      end
    endgenerate
endmodule
