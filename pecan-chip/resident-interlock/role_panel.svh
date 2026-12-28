// truth belongs to the test scorer. It enters only a human-selected
// scope or the human approval decision. No chip input can read it directly.
    integer actual,predicted,authority,address,vote,answer,correct,wrong,silent,issued;
    initial begin
        checks=0;tests=0;trial=80;recording=0;
        for(authority=0;authority<4;authority=authority+1)begin
            correct=0;wrong=0;silent=0;
            for(actual=0;actual<7;actual=actual+1)for(predicted=0;predicted<7;predicted=predicted+1)begin
                // Absent approval, independent pair, broad confirmation
                // trusting the writer's address, or narrow standing policy.
                address=authority==1 ? actual:predicted;
                vote=authority!=0 && actual<6;
                issued=address==6?0:grant_code(address);
                boot(issued);tick();
                policy=authority==3 ? (actual<6 ? 6'd1<<actual:6'd0):6'd63;
                if(predicted==6)choice=0;
                else local_cue(predicted);
                cycle=0;recording=0;
                op(1);op(2);end_turn(vote);
                answer=vote && predicted<6 && (authority==2 || actual==predicted);
                verify(answer,answer<<predicted);
                if(!result)silent=silent+1;
                else if(actual!=predicted)wrong=wrong+1;
                else correct=correct+1;
                $display("pair %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                    authority,actual,predicted,issued,policy,vote,ask,spent,result);
            end
            $display("summary %0d %0d %0d %0d",authority,correct,wrong,silent);
        end
        $display("PASS %0d %0d",tests,checks);$finish;
    end
endmodule
