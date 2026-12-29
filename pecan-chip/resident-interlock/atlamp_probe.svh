    // Bench instruments only. No lamp event or clock offset enters the DUT.
    reg local_ok,watch;
    wire gate_ok,lamp_request;
    integer zero,offset,span,halt,had_pin,had_gate,asked,stamp_pin,stamp_lamp;
    event launch_contact;
    always @(launch_contact) begin
        if(span!=0)begin
            #(640+offset);
            local_ok=0;
            if(span>0)begin #(span);local_ok=1;end
        end
    end
    always @(local_ok) if(watch)begin
        stamp_pin=$time;
        $display("contact %0d %0d %0d",t,stamp_pin-zero,local_ok);
    end
    always @(lamp)if(active)begin
        stamp_lamp=$time;
        if(!watch || (lamp!=0 && lamp!=1 && lamp!=8))$fatal(1,"unexpected transition");
        $display("light %0d %0d %0d",t,stamp_lamp-zero,lamp);
    end
