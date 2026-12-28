// A separate observer counts local rising edges, forgets on loss of any
// sensor between edges and tracks the first true button transition.
// No delay assumptions here. A clock period has no physical unit.
module settle_order #(parameter integer KIND=0, TEST=0)(
 input wire [1:0] choose,input wire power,enabled,review,healthy,split,
 input wire [5:0] cmd,p,l,r,
 output wire bad
);
    reg [1:0] sub=0,op=3;
    reg boot=0,run=0,step=0,armed=0,valid=0,distinct=0,press=0,clk=0;
    reg [5:0] request=0,primary=0,optical_l=0,optical_r=0;
    reg first=0,again=0;
    wire settled,at_press,pending,deliver,agree;
    settle_guard #(.KIND(KIND)) gate(.*);

    // A and B are exact one-hot patterns. A change of physical word even
    // without a local tick invalidates the previous history.
    wire [1:0] word=!run || !valid || !distinct ? 0 :
            primary==1 && optical_l==1 && optical_r==1 ? 1 :
            primary==8 && optical_l==8 && optical_r==8 ? 2 : 0;
    wire fits=(word==1 && request==1)||(word==2 && request==8);
    reg [1:0] last=0,age=0,contact=0;
    reg was_sampled=0,early=0,expired=0,missed=0,correct_at_edge=0;
    wire next_tick=op==2 && sub==1;
    wire fresh_click=(op==0 && !press);
    wire prior_window=fits && word==last && age>=2;
    wire good=prior_window && armed && step && !again && first && contact==word;
    wire expected=good && was_sampled;
    wire accepted=run && step && armed && deliver;
    always @($global_clock)begin
        sub<=sub+1'b1;
        if(sub==0)begin
            run<=boot && power;boot<=1;step<=enabled;armed<=review;valid<=healthy;distinct<=split;
            op<=choose;request<=cmd;primary<=p;optical_l<=l;optical_r<=r;
        end
        if(sub==1)begin
            if(op==0)press<=1;
            if(op==1)press<=0;
            if(op==2)clk<=1;
            if(!run)begin
                first<=0;again<=0;last<=0;age<=0;contact<=0;
                was_sampled<=0;early<=0;expired<=0;missed<=0;correct_at_edge<=0;
            end else begin
                last<=word;
                if(op==2)begin
                    age<=!fits ? 0 : word!=last || age==0 ? 1 : 2;
                    was_sampled<=good && press;
                end else if(!word || word!=last)age<=0;
                // The light stayed constant in one counterexample, but a different
                // requested word was clocked. Reacquiring the display must
                // not revive a held press on the superseded request.
                if((word!=contact || (op==2 && !fits)) && |contact)begin
                    contact<=0;expired<=1;
                    if(op!=2)missed<=1;
                end
                if(fresh_click)begin
                    if(first)again<=1;
                    else begin
                        first<=1;early<=!prior_window;
                        if(prior_window && armed)begin contact<=word;correct_at_edge<=1;end
                    end
                end
            end
        end
        if(sub==2)clk<=0;
    end
    wire violation=accepted!=expected;
    assign bad=boot && next_tick && (TEST==0?violation:
        TEST==1? (accepted && !press && expected && request==1) :
        TEST==2? (accepted && press && expected && request==8) :
        TEST==3? (accepted && !again && early && press && prior_window && !expected) :
        TEST==4? (accepted && !again && correct_at_edge && expired && missed && !expected) :
        TEST==5? (accepted && !again && correct_at_edge && !was_sampled && !expected) :
        TEST==6? (accepted && !again && early && !expected) :
        TEST==7? (first && expired && missed && prior_window && press && !again && !accepted) :
        TEST==8? (first && early && prior_window && !again && press && !accepted) : 1'b0);
endmodule
