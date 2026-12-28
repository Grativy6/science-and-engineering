// Three readings of ONE six-lamp panel, all taken at the first contact.
// 0 two to identify, all three to spend (selected)
// 1 two to identify and to pass this check
// 2 primary only, 3 ignore duplicated optical paths, 4 bitwise vote,
// 5 require agreement of only primary and the first optical channel.
module light_vote #(parameter integer KIND=0)(
    input wire [5:0] primary,left,right,input wire [2:0] quality,
    input wire separate,output wire known,unanimous,
    output wire [5:0] result,output wire agreement_for_write
);
    wire pl=quality[0] && quality[1] && primary==left;
    wire pr=quality[0] && quality[2] && primary==right;
    wire lr=quality[1] && quality[2] && left==right;
    wire quorum=pl || pr || lr;
    wire paths=KIND==3 || separate;
    assign unanimous=separate && pl && pr;
    wire [5:0] by_bit=(primary & left)|(primary & right)|(left & right);
    assign known=KIND==2 ? quality[0] : KIND==5 ? pl :
        KIND==4 ? separate && &quality : paths && quorum;
    assign result=!known ? 0 : KIND==4 ? by_bit :
                  KIND==2 || KIND==5 || pl || pr ? primary:left;
    assign agreement_for_write=KIND==0 ? unanimous:known;
endmodule

module light_capture #(parameter integer KIND=0)(
    input wire clk,run,press,armed,input wire [5:0] shown,
    input wire [5:0] sensed,optic_l,optic_r,input wire [2:0] valid,
    input wire [1:0] groups,
    output wire recorded,known,unanimous,matched,duplicate,may_program,
    output wire [5:0] card,output wire [17:0] reports,
    output wire [2:0] quality,output wire separate
);
    reg full,again,eligible,target_b,apart;
    reg [17:0] bank;
    reg [2:0] status;
    always @(posedge press or negedge run)begin
        if(!run)begin
            full<=0;again<=0;eligible<=0;target_b<=0;apart<=0;bank<=0;status<=0;
        end else if(!full)begin
            full<=1;bank<={optic_r,optic_l,sensed};status<=valid;
            apart<=groups[0]!=groups[1];
            eligible<=armed && (shown==1 || shown==8);
            target_b<=shown==8;
        end else again<=1;
    end
    // The source registers are held until reset. Only the ready level
    // crosses the two local stages. Any later contact can veto immediately.
    (* ASYNC_REG="TRUE" *) reg [1:0] ready;
    always @(posedge clk or negedge run)
        if(!run)ready<=0;else ready<={ready[0],full};
    assign recorded=ready[1];
    assign duplicate=again;
    assign reports=recorded?bank:0;
    assign quality=recorded?status:0;
    assign separate=recorded && apart;
    wire grant_match;
    light_vote #(.KIND(KIND)) vote(.primary(reports[5:0]),.left(reports[11:6]),
        .right(reports[17:12]),.quality(quality),.separate(separate),.known(known),
        .unanimous(unanimous),.result(card),.agreement_for_write(grant_match));
    assign matched=recorded && known && eligible && card==(target_b?8:1);
    assign may_program=matched && grant_match && !duplicate && card==shown &&
                       (card==1 || card==8);
endmodule
