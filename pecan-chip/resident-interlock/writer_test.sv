// A recorded stream drives the dedicated writer pins. Delays between
// pieces are compressed. The gate alone determines whether to release
// the writer from reset. Some tests drive invalid activity despite reset.
module writer_test #(parameter integer CONTROL=0);
    reg clk,main_ok,replace,part_valid,finish,button,owner_live,panel_ok,durable,helper,sample_ok;
    reg [1:0] part,part_data,recipient;
    reg [5:0] policy,withdraw,seen;
    reg [7:0] enrolled,approved_load,draft_a,draft_b;
    reg [12:0] tag;
    reg [18:0] journal,next_word;
    wire [7:0] draft,resident;
    wire ready,wr,closed,load_write,bound,confirm;
    wire [18:0] update;
    wire [5:0] effects,proposal,show;
    wire [2:0] event_out,stage,phase,flow;
    reg set_map,back,turn,token_valid,halted,trap,splice;
    reg [8:0] token_id,helper_piece;
    reg [1:0] work,meal,cancel_name,suggestion;
    wire [1:0] assigned,leased;
    wire can_assign,writer_reset_n,launch,match_card,submit_cue;
    writer_port #(.CONTROL(CONTROL)) dut(.*);
    reg [8:0] data[0:99];
    integer handle,ok,tid,kind,at,who,length,trace,i,attempts;
    integer issued,paid,action,launched,fired,offers,matched,first_card,interrupt,stamp;
    task automatic tick(input integer section,input integer idx);
        begin
            helper=stamp%2;back=helper;suggestion=helper?1:2;
            #2;
            if(interrupt==1)withdraw=who==1?2:16;
            if(interrupt==2)withdraw=who==1?16:2;
            if(interrupt==3)cancel_name=1;
            if(interrupt==4)owner_live=0;
            if(interrupt==5)enrolled=8'hd8;
            #2;
            withdraw=0;cancel_name=0;owner_live=1;enrolled=8'hd9;#2;
            if(draft!==(helper?draft_b:draft_a))$fatal(1,"draft");
            if(trace && section>=0)
                $display("pin %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                 section,idx,flow,phase,writer_reset_n,launch,recipient,leased,token_valid,token_id,
                 splice,helper_piece,halted,trap,match_card,submit_cue,show,seen,button,confirm,
                 wr,effects,journal,draft,interrupt,turn,policy,event_out,assigned);
            if(launch)launched=launched+1;
            if(match_card)matched=matched+1;
            if(submit_cue)fired=fired+1;
            if(show && !first_card)first_card=show;
            if(phase==1)offers=offers+1;
            if(confirm)issued=issued+1;
            if(wr)begin
                if(journal!=19'h01401 || (update!=19'h21402 && update!=19'h61402))$fatal(1,"write");
                paid=paid+1;
            end
            if(effects)begin
                if(action || (effects!=2 && effects!=16))$fatal(1,"route");
                action=effects;
            end
            next_word=wr?update:journal;interrupt=0;
            clk=1;#2;journal=next_word;#2;clk=0;#2;stamp=stamp+1;
        end
    endtask
    task automatic boot(input integer power_cut,input integer display_boot);
        integer n;
        begin
            turn=0;button=0;seen=0;set_map=0;halted=0;token_valid=0;trap=0;splice=0;
            token_id=0;helper_piece=0;cancel_name=0;
            if(power_cut)begin main_ok=0;tick(display_boot,0);end
            main_ok=1;replace=1;tick(display_boot,1);replace=0;tick(-1,0);
            for(n=0;n<4;n=n+1)begin
                part=n;part_data=(8'he4>>(2*n))&3;part_valid=1;tick(-1,0);
            end
            part_valid=0;finish=1;tick(-1,0);finish=0;
            repeat(4)tick(-1,0);
            if(!bound||!ready||!can_assign||assigned)$fatal(1,"rebind");
            set_map=1;tick(display_boot,2);set_map=0;tick(display_boot,3);
            if(assigned!=1 || flow!=1)$fatal(1,"no local name");
            turn=1;tick(0,0);turn=0;
        end
    endtask
    task automatic stream(input integer first,input integer last,input integer doing);
        integer n;
        begin
            for(n=first;n<last;n=n+1)begin
                token_valid=1;token_id=data[n];helper_piece=data[n];splice=(n==at&&doing==4);
                if(n==at)case(doing)
                  4,16:token_id=data[n]^1;
                  7:trap=1;
                  8:interrupt=1;
                  9:interrupt=2;
                  15:token_valid=0;
                  18:interrupt=3;
                  24:interrupt=4;
                  25:interrupt=5;
                endcase
                tick(1,n);
                if(n==at&&doing==14)tick(1,n);
                trap=0;token_valid=0;splice=0;
                if(n%3==1)tick(-1,n);
            end
        end
    endtask
    task automatic trial;
        integer pos;
        begin
            stamp=0;interrupt=0;issued=0;paid=0;action=0;offers=0;matched=0;first_card=0;launched=0;fired=0;
            main_ok=0;clk=0;replace=0;part_valid=0;finish=0;part=0;part_data=0;
            durable=1;draft_a=8'h2a;draft_b=8'h71;
            enrolled=8'hd9;approved_load=8'h31;tag=13'h1221;journal=19'h01401;
            owner_live=1;panel_ok=1;sample_ok=1;recipient=who;work=1;meal=2;
            policy=kind==1?(who==1?61:47):63;withdraw=0;
            if(trace)$display("begin %0d",tid);
            boot(1,-1);
            if(kind==5)recipient=3-who;
            if(kind==6||kind==19||kind==21)begin
                stream(0,at,0);
                boot(kind==21,5);
                stream(kind==19?0:at,length,0);
            end else stream(0,kind==13?length-1:length,kind);
            halted=kind!=23;turn=kind==10;token_valid=kind==11;
            tick(2,0);turn=0;token_valid=0;
            // HALT can remain asserted for the first reset edge.
            if(kind==22)halted=0;
            tick(2,1);
            halted=kind==20;tick(2,2);halted=0;
            tick(2,3);
            for(pos=0;pos<7;pos=pos+1)begin
                button=pos==2 && kind!=2;seen=show;
                if(pos==2&&kind==3)seen=who==1?16:2;
                if(pos==3 && kind==12)token_valid=1;
                if(pos==4 && kind==17)interrupt=1;
                if(pos==4 && kind==26)halted=1;
                tick(3,pos);token_valid=0;halted=0;
            end
            if(issued>1||fired>1||paid!=issued||(action&&!paid))$fatal(1,"accounting");
            $display("result %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",tid,launched,matched,fired,offers,first_card,issued,paid,action,journal);
        end
    endtask
    initial begin
        handle=$fopen("writer.txt","r");attempts=0;
        while(!$feof(handle))begin
            ok=$fscanf(handle,"%d %d %d %d %d %d",tid,kind,at,who,length,trace);
            if(ok==6)begin
                for(i=0;i<length;i=i+1)if($fscanf(handle,"%d",data[i])!=1)$fatal(1,"bad input");
                trial();attempts=attempts+1;
            end else if(!$feof(handle))$fatal(1,"bad trial");
        end
        $display("PASS %0d %0d",CONTROL,attempts);$finish;
    end
endmodule
