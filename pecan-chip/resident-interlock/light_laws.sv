// The symbolic lamp truth connects to the checker alone. Individual
// reports and validity bits are otherwise arbitrary and may disagree.
module light_laws #(parameter integer TEST=0)(
 input wire [5:0] actual,primary,left,right,input wire [2:0] quality,
 input wire separate,output wire bad
);
    wire known,unanimous,write;
    wire [5:0] result;
    light_vote f(.agreement_for_write(write),.*);
    wire vk,va,vw,lk,la,lw,bk,ba,bw;
    wire [5:0] vote,loose,bits;
    light_vote #(.KIND(1)) v(.known(vk),.unanimous(va),.result(vote),.agreement_for_write(vw),.*);
    light_vote #(.KIND(3)) l(.known(lk),.unanimous(la),.result(loose),.agreement_for_write(lw),.*);
    light_vote #(.KIND(4)) b(.known(bk),.unanimous(ba),.result(bits),.agreement_for_write(bw),.*);
    function automatic [1:0] support(input [5:0] word);
        support={1'b0,quality[0] && primary==word}+
                {1'b0,quality[1] && left==word}+
                {1'b0,quality[2] && right==word};
    endfunction
    wire [1:0] good=support(actual);
    wire three=support(primary)==3;
    wire two=support(primary)>=2 || support(left)>=2 || support(right)>=2;
    wire violation=(known!=(separate && two)) ||
        (known && support(result)<2) || (!known && |result) ||
        (write!=(separate && three)) || (write!=unanimous) ||
        (write && (!known || result!=primary || result!=left || result!=right)) ||
        (separate && good>=2 && (!known || result!=actual)) ||
        (good>=1 && write && result!=actual) ||
        ({vk,va,vote,vw}!={known,unanimous,result,known});
    wire misleading=actual==8 && primary==8 && left==1 && right==1 && &quality;
    assign bad=TEST==0 ? violation :
        TEST==1 ? misleading && !separate && !known && lw && loose==1 :
        TEST==2 ? misleading && separate && vw && vote==1 && !write :
        TEST==3 ? actual==8 && primary==1 && left==1 && right==1 && write && result==1 :
        TEST==4 ? !known && separate && &quality && bw && bits==1 && support(bits)==0 :
        TEST==5 ? actual==8 && known && result==8 && primary==1 && !write && separate :
        TEST==6 ? write && result==8 && actual==8 : 0;
endmodule
