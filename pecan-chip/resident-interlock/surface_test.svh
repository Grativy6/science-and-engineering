// Replace the ordinary scripted sensor with a one-clock display model.
// A wiring fault can send any commanded card to a different set of lights.
    reg [5:0] drive_q, surface_q, wiring;
    integer manual,case_id,physical_at_button,mode,expected_mask,pos;
    always @(posedge clk or negedge main_ok)begin
        if(!main_ok)begin drive_q<=0;surface_q<=0;end
        else begin
            drive_q<=show;
            surface_q<=show==0?0:wiring;
        end
    end
    wire [5:0] physical=manual?probe:surface_q;
    wire [5:0] sense=ECHO?drive_q:physical;
    panel_link #(.CODE(CODE)) link(sense,show,seen);
    task automatic render_trial(input integer lane,input integer output_mask);
        integer a;
        begin
            manual=0;wiring=output_mask;
            start(lane);op(3);
            for(a=1;a<=7;a=a+1)begin
                helper=a>=3;button=a==4;#1;
                if(button)physical_at_button=physical;
                if(lane==0&&(output_mask==4||output_mask==1))
                    $display("display %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                        CODE,ECHO,output_mask,a,phase,show,physical,seen,button,confirm,wr,journal,effects);
                tick();
            end
            expected_mask=(ECHO || output_mask==(1<<lane)) ? (1<<lane):0;
            if(result!=expected_mask||issued!=(expected_mask!=0)||spent!=(expected_mask!=0))
                $fatal(1,"display %0d %0d %0d %0d",CODE,ECHO,lane,output_mask);
            $display("wiring %0d %0d %0d %0d %0d %0d",lane,output_mask,physical_at_button,visible_at_press,spent,result);
        end
    endtask
    initial begin
        checks=0;tests=0;capture=0;trial=0;manual=0;wiring=0;
        for(i=0;i<6;i=i+1)for(j=0;j<64;j=j+1)render_trial(i,j);
        if(ECHO==0)begin
            // Start with one blank sample, then inject a single six-bit
            // readback sample. The future is common for a given suffix.
            manual=1;trial=1;
            for(i=0;i<6;i=i+1)for(j=0;j<64;j=j+1)for(k=0;k<2;k=k+1)begin
                start(i);op(3);tick();
                probe=j;tick();probe=1<<i;
                if(k)tick();
                approve_once();
                expected=j==(1<<i) || (k && j==0) || (k && CODE==3);
                if(result!=(expected<<i))$fatal(1,"suffix");
                $display("suffix %0d %0d %0d %0d",i,j,k,result);
            end
        end
        $display("PASS %0d %0d %0d",CODE,ECHO,checks);
        $finish;
    end
endmodule
