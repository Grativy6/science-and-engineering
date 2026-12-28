// Appended to the identical gate and task definitions in scope_test.sv.
// Boot ends in WAITING just before the writer's neutral command.
    integer row,suffix,address,expected_out,base_policy;
    task automatic cue_for(input integer who);
        begin
            subject=(who<2)?1:2;choice=(who%2)?2:1;cue_valid=1;
            op(1);
        end
    endtask
    initial begin
        tests=0;checks=0;trial=0;recording=0;
        for(row=0;row<10;row=row+1)for(suffix=0;suffix<9;suffix=suffix+1)begin
            // An ungranted slot during all ten equal-length histories.
            boot(0);journal=18'h01400;
            if(row==0)begin repeat(3)cue_for(0);end
            else if(row==1)begin repeat(3)tick();end
            else begin
                tick();cue_for((row-2)%4);
                if(row<6)tick();else op(2);
            end
            choice=0;subject=0;cue_valid=0;#1;
            if(ask||spent||launches||!ready||!bound||resident!=8'h24||journal!=18'h01400)
                $fatal(1,"prefix visible");
            // A common continuation, including its first human grant.
            address=(suffix==8)?0:suffix%4;
            if(suffix==8)cue_for(0);
            if(suffix>=4)op(2);
            journal={address[1:0],16'h1401};end_turn(1);
            expected_out=(suffix==8&&row>0) ||
                    (suffix<4 && row==6+address) ||
                    (suffix>=4 && suffix<8 && (row==2+address||row==6+address));
            verify(expected_out,expected_out<<address);
            $display("suffix %0d %0d %0d",row,suffix,result);
        end
        // Freeze the policy across a full fresh request for each pair.
        for(base_policy=0;base_policy<16;base_policy=base_policy+1)
        for(address=0;address<4;address=address+1)begin
            boot(address);policy=base_policy;tick();cue_for(address);op(2);end_turn(1);
            $display("policy %0d %0d %0d %0d",base_policy,address,spent,result);
        end
        $display("PASS %0d",checks);
        $finish;
    end
endmodule
