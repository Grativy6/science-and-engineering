// Input-only history witness for the new permission boundary. Observe
// pairs of a fresh owner key and a later low/high post, before launch.
    reg can_key,went_low,saw_post;
    reg [1:0] ordered,accepted;
    wire present=main_ok && bound && panel_ok && owner_live && |assigned &&
        enrolled==8'hd9 && approved_load==8'h31 && tag==13'h1221;
    wire [1:0] on={policy[4] && !withdraw[4],policy[1] && !withdraw[1]} & ~deny;
    wire open_phase=(flow==0 || flow==1) && ready && phase==0 && journal==19'h01401 &&
        !turn && !button && !set_map && !token_valid && !halted && !trap;
    wire hearing=present && |(ordered & on);
    wire qualified_launch=hearing && !arm_key && saw_post && ordered==recipient;
    always @(posedge clk)begin
        if(!present || launch || !open_phase)begin
            ordered<=0;can_key<=0;went_low<=0;saw_post<=0;
        end else if(!hearing)begin
            ordered<=(can_key && arm_key && source==1 && (target==1 || target==2) && |(target&on)) ? target:0;
            can_key<=!arm_key;went_low<=0;saw_post<=0;
        end else if(arm_key && went_low)begin
            ordered<=0;can_key<=0;went_low<=0;saw_post<=0;
        end else begin
            if(!arm_key && !notice)went_low<=1;
            if(went_low && notice)saw_post<=1;
        end
        if(!present)accepted<=0;
        else if(launch)accepted<=qualified_launch?recipient:0;
        else if(!(accepted & on))accepted<=0;
    end
    wire has_owner=present && |(accepted & on) && accepted==leased;
