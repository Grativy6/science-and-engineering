// Interactive bench: a button on any one sample, held high or never.
// Both matched controllers see identical human timing and feedback.
    integer scene_id,press_at,a,kind;
    initial begin
        checks=0;tests=0;trial=0;capture=0;
        for(scene_id=0;scene_id<10;scene_id=scene_id+1)begin
            for(press_at=-2;press_at<=10;press_at=press_at+1)begin
                start(2);
                trial=13*scene_id+press_at+2;capture=1;
                for(a=0;a<=13;a=a+1)begin
                    command=a==0?3:0;
                    button=press_at==-2 || a==press_at;
                    seen=a<2?0:4;
                    helper=a>=3;
                    if(scene_id==1 && a==3)begin command=1;choice=1;end
                    if(scene_id==1 && a==4)command=2;
                    if(scene_id==2 && a>=2)seen=1;
                    if(scene_id==3 && a==1)seen=4;
                    if(scene_id==4 && a>=6)seen=0;
                    if(scene_id==5 && a==7)owner_live=0;
                    if(scene_id==6 && a==7)withdraw=2;
                    if(scene_id==7 && a==7)replace=1;
                    if(scene_id==8 && a==3)begin command=1;choice=3;end
                    if(scene_id==8 && a==4)command=2;
                    if(scene_id==9 && a==6)main_ok=0;
                    tick();replace=0;withdraw=0;owner_live=1;
                end
                capture=0;
                $display("case %0d %0d %0d %0d %0d %0d",FAULT,trial,issued,spent,result,visible_at_press);
                if(!FAULT)begin
                    if(result && (result!=4 || visible_at_press!=result))$fatal(1,"different label");
                    if(result && (press_at<3 || press_at>8))$fatal(1,"old press");
                    if(scene_id==0 && (result!=((press_at>=3 && press_at<=8)?4:0)))$fatal(1,"live");
                    if((scene_id==1||scene_id==2||scene_id==3||scene_id==8)&&result)$fatal(1,"stale card");
                end
            end
        end
        $display("PASS %0d %0d",FAULT,checks);$finish;
    end
endmodule
