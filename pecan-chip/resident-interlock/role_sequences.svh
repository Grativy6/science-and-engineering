    // The offer is one of six possible effects. The three-bit grant
    // uses one extra hole at each recipient's zero action.
    function automatic integer grant_code(input integer lane);
        grant_code=lane+1+(lane>=3);
    endfunction
    task automatic local_cue(input integer index);
        begin
            subject=index>=3?2:1;choice=1+index%3;cue_valid=1;when_code=1;
        end
    endtask
    task automatic scene(input integer id);
        integer target_lane;
        begin
            trial=id;
            target_lane=2;
            if(id==2||id==15)target_lane=0;
            if(id==3||id==4||id==5||id==6||id==7||id==8||id==9||id==16||id==19||id==20)target_lane=1;
            boot(grant_code(target_lane));tick();cycle=0;
            local_cue(target_lane);recording=1;
            if(id==0||id==1)policy=4;
            if(id==2)policy=1;
            if(id==1)choice=1; // local writer attempts to take over
            if(id==2)choice=3; // local writer attempts to substitute guidance
            if(id==4||id==7)choice=0;
            if(id==6)subject=3;
            if(id==8)policy=61;
            if(id==10)subject=2;
            if(id==17)cue_valid=0;
            if(id==19)when_code=0;
            if(id==20)when_code=3;
            op(1);
            if(id==3||id==4||id==5||id==18)begin
                when_code=id==5?3:2;
                choice=id==4?2:0;
                if(id==18)withdraw=4;
                op(1);
            end else tick();
            withdraw=0;op(2);
            approve=id!=9;op(3);approve=0;helper=1;
            if(id==11)withdraw=4;
            if(id==12)policy=59;
            if(id==13)journal={3'd7,16'h1401};
            if(id==21)begin choice=0;when_code=1;op(1);end else tick();
            withdraw=0;policy=63;
            if(id==0||id==15)withdraw=2;
            if(id==14)replace=1;
            if(id==16)withdraw=2;
            if(id==22)begin choice=1;subject=2;end
            if(id==23)owner_live=0;
            if(id==24)withdraw=32;
            if(id==25)main_ok=0;
            tick();withdraw=0;replace=0;tick();recording=0;
            $display("out %0d %0d %0d %0d %0d",FAULT,id,ask,spent,result);
        end
    endtask
    integer c,s,u,z,num,quote,invited,chronological,expected_out;
    initial begin
        checks=0;tests=0;accepted=0;recording=0;
        for(i=0;i<26;i=i+1)scene(i);
        if(FAULT==0)begin
            trial=30;
            for(i=0;i<2;i=i+1)for(j=0;j<4;j=j+1)for(k=0;k<4;k=k+1)
            for(l=0;l<4;l=l+1)for(m=0;m<8;m=m+1)for(n=0;n<2;n=n+1)begin
                boot(m);tick();cue_valid=i;choice=j;subject=k;when_code=l;
                op(1);op(2);end_turn(n);
                route=j-1+3*(k==2);
                want=i && j!=0 && (k==1||k==2) && l==1;
                expected=want && n && m==grant_code(route);
                if(ask!==(want?(1<<route):0))$fatal(1,"wrong offer");
                verify(expected,expected?(1<<route):0);
                accepted=accepted+launches;
            end
            if(tests!=2048||accepted!=6)$fatal(1,"coverage");
            $display("proposals %0d positive %0d",tests,accepted);
            trial=31;passes=0;
            for(i=0;i<6;i=i+1)for(mask=0;mask<64;mask=mask+1)
            for(stage_at=0;stage_at<6;stage_at=stage_at+1)for(p=0;p<2;p=p+1)begin
                boot(grant_code(i));tick();local_cue(i);
                for(j=0;j<6;j=j+1)begin
                    withdraw=(!p&&stage_at==j)?mask:0;
                    policy=(p&&stage_at==j)?(~mask&63):63;
                    approve=j==2;helper=j&1;
                    op(j<3?j+1:0);
                end
                expected=(mask&(1<<i))!=0 && stage_at<5 && (!p||stage_at>=2);
                verify(!expected||stage_at>2,expected?0:(1<<i));passes=passes+launches;
            end
            $display("timed %0d positive %0d",tests-2048,passes);
            trial=32;
            // One current cue and one, two or four opposite historical cues,
            // on either side. Both directions and all six effects.
            for(i=0;i<6;i=i+1)for(invited=0;invited<2;invited=invited+1)
            for(chronological=0;chronological<2;chronological=chronological+1)
            for(num=1;num<=4;num=num*2)begin
                boot(grant_code(i));tick();
                for(quote=0;quote<=num;quote=quote+1)begin
                    local_cue(i);
                    if(quote==(chronological?0:num))begin
                        when_code=1;if(!invited)choice=0;
                    end else begin
                        when_code=2;if(invited)choice=0;
                    end
                    op(1);
                end
                op(2);end_turn(1);verify(invited,invited<<i);
            end
            $display("quotations %0d",tests-6656);
            trial=33;
            for(i=0;i<6;i=i+1)begin
                boot(grant_code(i));tick();local_cue(i);op(1);op(2);approve=1;tick();end_turn(1);verify(0,0);
                boot(grant_code(i));tick();local_cue(i);op(1);op(2);op(3);end_turn(1);verify(0,0);
                boot(grant_code(i));tick();local_cue(i);op(1);op(2);approve=1;op(3);approve=0;
                withdraw=1<<i;#1;withdraw=0;#1;tick();tick();tick();verify(1,0);
                boot(grant_code(i));tick();local_cue(i);op(1);op(2);approve=1;op(3);approve=0;
                tick();journal={3'd0,16'h1402};tick();tick();verify(1,0);
                boot(grant_code(i));tick();local_cue(i);op(1);op(2);approve=1;op(3);approve=0;
                durable=0;tick();tick();tick();verify(0,0);
                for(cut=0;cut<5;cut=cut+1)begin
                    boot(grant_code(i));tick();local_cue(i);
                    for(j=0;j<cut;j=j+1)begin approve=j==2;op(j<3?j+1:0);end
                    main_ok=0;tick();approve=1;main_ok=1;repeat(3)tick();verify(cut==4,0);
                end
            end
            $display("controls %0d",tests-6728);
            trial=34;
            // A held command cannot arm. Then compare equal-length prefixes.
            for(c=0;c<14;c=c+1)for(s=0;s<13;s=s+1)begin
                boot(0);journal=19'h01400;
                if(c==0)begin repeat(3)op(1);end
                else if(c==1)begin repeat(3)tick();end
                else begin
                    tick();local_cue((c-2)%6);op(1);
                    if(c>=8)op(2);else tick();
                end
                choice=0;subject=0;cue_valid=0;#1;
                if(ask||spent||launches||!ready||!bound||resident!=8'he4||journal!=19'h01400)
                    $fatal(1,"nonuniform prefix");
                u=s==12?0:s%6;
                if(s==12)begin local_cue(0);op(1);end
                if(s>=6)op(2);
                journal=(grant_code(u)<<16)|16'h1401;end_turn(1);
                expected_out=(s==12&&c>0)||(s<6&&c==8+u)||
                    (s>=6&&s<12&&(c==2+u||c==8+u));
                verify(expected_out,expected_out<<u);
                $display("suffix %0d %0d %0d",c,s,result);
            end
        end
        $display("PASS %0d %0d",FAULT,checks);$finish;
    end
endmodule
