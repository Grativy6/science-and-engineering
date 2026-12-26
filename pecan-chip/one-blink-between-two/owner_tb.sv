// Compare one shared gate against two disconnected owners of an equivalent
// initial grant. Inputs carry a verified handle, never a weight digest.
module owner_tb #(parameter ATOMIC=0);
    reg clk=0,rst=0,stop=0,u=0,g=0,l=0,r=0;
    reg [3:0] child=15,grant=15,left=15,right=15;
    wire [4:0] head;
    wire idle,ack,hold;
    wire [1:0] combined,isolated_l,isolated_r;
    integer shared_hits=0,split_hits=0,split_edges=0;
    reg was_high=0;
    pecan_owner #(.ATOMIC(ATOMIC)) shared_owner(clk,rst,stop,u,child,g,grant,l,left,r,right,idle,ack,hold,head,combined);
    pecan_owner #(.ATOMIC(ATOMIC)) copy_l(clk,rst,stop,u,child,g,grant,l,left,1'b0,4'd15,,,,,isolated_l);
    pecan_owner #(.ATOMIC(ATOMIC)) copy_r(clk,rst,stop,u,child,g,grant,1'b0,4'd15,r,right,,,,,isolated_r);

    task tick;
        begin
            #1;clk=1;#1;
            if(hold||combined==3)$fatal(1,"unsafe state");
            if(combined)shared_hits=shared_hits+1;
            if(isolated_l)split_hits=split_hits+1;
            if(isolated_r)split_hits=split_hits+1;
            // Also observe a single ideal actuator driven by either split output.
            if((|isolated_l || |isolated_r) && !was_high)split_edges=split_edges+1;
            was_high=|isolated_l || |isolated_r;
            clk=0;#1;
        end
    endtask
    task adopt(input [3:0] node);
        begin child=node;u=1;tick();u=0;repeat(8)tick();end
    endtask
    task issue(input [3:0] node);
        begin grant=node;g=1;tick();g=0;repeat(8)tick();end
    endtask
    task reboot;
        begin rst=0;tick();rst=1;repeat(2)tick();end
    endtask
    initial begin
        reboot();
        if(head!=0)$fatal(1,"factory");
        adopt(1);issue(1);adopt(4); // A -> AB drops the unused grant
        if(head!=12)$fatal(1,"grant followed update");
        issue(4);reboot();
        if(head!=13)$fatal(1,"grant did not survive");
        adopt(5); // BA is not a child of AB
        r=1;right=5;repeat(9)tick();
        if(head!=13 || shared_hits!=0 || split_hits!=0)$fatal(1,"BA changed AB");
        // Duplicate the exact AB identity on both lanes.
        l=1;left=4;right=4;repeat(16)tick();
        reboot();repeat(16)tick();issue(4);
        if(shared_hits!=1 || split_hits!=2 || head!=14)$fatal(1,"ownership count");
        $display("PASS owner ATOMIC=%0d: identical handle on both lanes, shared=%0d split=%0d after resets and retries",ATOMIC,shared_hits,split_hits);
        if(split_edges!=1)$fatal(1,"two simultaneous pulses overlap");
        // Advance all three journals from AB to ABA. Start a new experiment
        // with a fresh panel action, now delivering the two requests apart.
        l=0;r=0;adopt(7);issue(7);
        if(head!=22)$fatal(1,"new grant");
        shared_hits=0;split_hits=0;split_edges=0;
        l=1;left=7;repeat(12)tick();l=0;
        reboot();
        r=1;right=7;repeat(12)tick();r=0;
        if(shared_hits!=1 || split_hits!=2 || split_edges!=2 || head!=23)
            $fatal(1,"separated light edges");
        $display("PASS one ideal load ATOMIC=%0d: split simultaneous=1, staggered=%0d, shared staggered=%0d",ATOMIC,split_edges,shared_hits);
        $finish;
    end
endmodule
