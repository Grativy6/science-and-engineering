// A single complete loading sequence, not arbitrary interrupted packet order.
// Decision at step 22. Step 27 is the first possible rising drive edge.
// Read on the following clock, with veto and button restored at that read.
// The dummy draft can change at every step. No helper payload is constrained.
module authority_test(input wire clk,output wire bad,yes,no,late);
    (* anyconst *) reg [31:0] fields;
    (* anyconst *) reg [1:0] choice;
    (* anyconst *) reg [6:0] holds,stops,swaps;
    (* anyconst *) reg early;
    (* anyseq *) reg [7:0] draft;
    reg [5:0] n=0;
    always @(posedge clk)n<=n+1;
    wire [2:0] k=n-22;
    wire deciding=n>=22 && n<=28;
    wire owner=deciding ? holds[k] : n>28 || (n==21 && early);
    wire stop=deciding && stops[k];
    wire change=deciding && swaps[k];
    wire [2:0] op=n==0 ? 0 : n<=4 ? 4 : n<=20 ? 1 : n==21 ? 3 : n==22 ? 5 : 7;
    wire [7:0] data=n==1 ? fields[31:24] : n==2 ? fields[23:16] :
        n==3 ? fields[15:8] : n==4 ? fields[7:0] : n<=20 ? 8'h5a :
        n==21 ? 0 : draft;
    wire [7:0] command={change,stop,owner,n==22 ? choice:2'b00,op};
    wire [7:0] result;
    tt_um_pecan_ember unit(command,result,data,,,1'b1,clk,n!=0);
    wire right=(fields==32'hd9e131b5 || fields==32'hd9e131b6) && !early && choice==1;
    wire first_ok=right && &holds[5:0] && !(|stops[5:0]) && !(|swaps[5:0]);
    wire second_ok=first_ok && holds[6] && !stops[6] && !swaps[6];
    // At n=28 the input pins already carry the second sample. The direct
    // inhibit can cut the first pulse short before the next rising edge.
    wire expected=(n==28 || n==29) && second_ok;
    assign bad=n>0 && result[7]!=expected;
    assign yes=n==29 && result[7];
    assign no=n==29 && !result[7] && !right && &holds && !early && !(|stops) && !(|swaps);
    assign late=n==29 && !result[7] && right && holds==7'b1011111 && !(|stops) && !(|swaps);
endmodule
