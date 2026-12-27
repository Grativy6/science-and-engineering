    // One residue-class total per clock. For f = r + 12j the stock
    // contribution of 1,2,3,4,6 is constant. Only 5 and 7 need correction.
    // At most 22 values of j fit below 260. The two periodic membership
    // words repeat with period 5 and 7, independent of the word being read.
    function automatic integer ones(input [21:0] v);
        integer u,c;
        begin
            c=0;
            for(u=0;u<22;u=u+1)c=c+{31'd0,v[u]};
            ones=c;
        end
    endfunction
    function automatic integer stripe(input integer r,wid,height,ks,trim7);
        integer k,j,constant_slots,left_hit,right_hit,rr,cc,t;
        reg [21:0] alive,lefts,rights,plus5,plus7;
        reg [4:0] l5,r5,x5;
        reg [6:0] l7,r7,x7;
        begin
            cc=height>r ? (height+11-r)/12:0;
            alive=(22'd1<<cc)-1'b1;
            constant_slots=0;left_hit=0;right_hit=0;
            for(k=1;k<=6;k=k+1)if(k!=5 && ks[k])begin
                constant_slots=constant_slots+(r+wid)/k+1-(r+k-1)/k;
                if(r%k==0)left_hit=1;
                if((r+wid)%k==0)right_hit=1;
            end
            l5=0;r5=0;x5=0;l7=0;r7=0;x7=0;
            if(ks[5])begin
                constant_slots=constant_slots+wid/5;
                for(j=0;j<5;j=j+1)begin
                    rr=(r+2*j)%5;
                    l5[j]=rr==0;r5[j]=(rr+wid)%5==0;
                    x5[j]=(rr==0 || rr+wid%5>=5);
                end
            end
            if(ks[7])begin
                constant_slots=constant_slots+wid/7;
                for(j=0;j<7;j=j+1)begin
                    rr=(r+5*j)%7;
                    l7[j]=rr==0;r7[j]=(rr+wid)%7==0;
                    x7[j]=(rr==0 || rr+wid%7>=7);
                end
            end
            plus5={x5[1:0],{4{x5}}};
            plus7={x7[0],{3{x7}}};
            lefts=left_hit!=0 ? '1:({l5[1:0],{4{l5}}}|{l7[0],{3{l7}}});
            rights=right_hit!=0 ? '1:({r5[1:0],{4{r5}}}|{r7[0],{3{r7}}});
            if(trim7!=0 && wid>6)
                rights={r7[0],{3{r7}}}|(r==0?22'd1:22'd0);
            alive=alive & lefts & rights;
            t=ones(alive)*constant_slots+ones(alive & plus5)+ones(alive & plus7);
            stripe=t*(256-wid);
        end
    endfunction
