// Behavioral storage survives reset. All input ports here are test fixtures.
module tray_tb;
    reg clk=0,reset_n=0,done=1;
    reg [154:0] snapshot=0;
    reg [2:0] command=0;
    reg [4:0] measured_four=0;
    reg [7:0] quantity=0;
    wire [2:0] value,preview,saved,spare;
    wire [7:0] trays;
    wire known,write,ready,locked;
    tray_rule format(snapshot,value);
    home_copy shelf(clk,reset_n,command,value,measured_four,quantity,done,
                    preview,saved,known,write,ready,locked,trays,spare);
    integer i,j,k,n,cut,t,q,edits,stored,correct,power=0,pairs=0,plans=0,decisions=0;
    reg [2:0] before_test;
    task tick;
        begin
            #1;if(write && done)edits=edits+1;
            clk=1;#1;clk=0;#1;
            if(^{saved,write,known,spare,trays}===1'bx)$fatal(1,"unknown");
        end
    endtask
    task present(input integer a,input integer b);
        begin
            snapshot=0;snapshot[148:144]=5;
            snapshot[8:0]=18+a/10;snapshot[17:9]=18+a%10;snapshot[26:18]=17;
            snapshot[35:27]=18+b/10;snapshot[44:36]=18+b%10;
        end
    endtask
    task setup(input integer cap);
        begin
            command=0;done=1;measured_four=0;reset_n=0;snapshot=0;edits=0;
            shelf.retained=cap;tick();reset_n=1;tick();
            if(!ready||preview||saved!=cap)$fatal(1,"startup");
        end
    endtask
    task pulse(input integer cmd);
        begin command=cmd;tick();command=0;tick();end
    endtask
    task test_edge(input integer m);
        begin
            // An unrelated packet replaces the offered value after sampling.
            if(m==1)begin present(2*j,3*j);command=1;end
            if(m==2)begin present(2*((j+1)%8),3*((j+1)%8));command=0;end
            if(m==3)command=1;
            if(m==4)command=0;
            if(m==5)begin command=2;measured_four=4*j;done=0;end
            if(m==6)begin command=0;measured_four=0;end
            if(m==8)done=1;
            tick();
        end
    endtask
    initial begin
        for(i=0;i<100;i=i+1)for(j=0;j<100;j=j+1)begin
            present(i,j);#1;
            correct=(i%2==0&&i>=2&&i<=14&&3*i==2*j)?i/2:0;
            if(value!==correct)$fatal(1,"report %d %d",i,j);
            pairs=pairs+1;
        end
        for(i=0;i<8;i=i+1)begin
            setup(i);
            for(n=0;n<256;n=n+1)begin
                quantity=n;#1;
                if(!i)begin if(known||trays||spare)$fatal(1,"unknown");end
                else if(!known || trays!=(n+i-1)/i || spare!=trays*i-n)$fatal(1,"packing");
                plans=plans+1;
            end
        end
        // All prior values, all proposals, and all five-bit observations.
        for(i=0;i<8;i=i+1)for(j=0;j<8;j=j+1)for(k=0;k<32;k=k+1)begin
            setup(i);present(2*j,3*j);pulse(1);
            if(preview!=j || saved!=i || edits)$fatal(1,"capture");
            present(2,3);measured_four=k;pulse(2);repeat(3)tick();
            correct=j!=0 && 4*j==k;
            if(saved!=(correct?j:i) || edits!=correct || locked || preview)$fatal(1,"witness");
            decisions=decisions+1;
        end
        for(i=0;i<8;i=i+1)for(j=1;j<=7;j=j+1)for(cut=0;cut<=11;cut=cut+1)begin
            setup(i);
            for(t=1;t<=cut;t=t+1)test_edge(t);
            before_test=saved;
            if(saved!=(cut>=8?j:i))$fatal(1,"write position");
            reset_n=0;command=2;done=1;measured_four=4*j;tick();reset_n=1;repeat(4)tick();
            if(ready||preview||saved!=before_test||write||edits!=(cut>=8))$fatal(1,"power");
            command=0;tick();pulse(2);repeat(2)tick();
            if(saved!=before_test || edits!=(cut>=8))$fatal(1,"resumed");
            power=power+1;
        end
        setup(6);present(10,15);pulse(1);pulse(3);
        if(preview||saved!=6||edits)$fatal(1,"cancel");
        pulse(4);repeat(3)tick();if(known||saved||edits!=1)$fatal(1,"forget");
        setup(5);present(12,18);pulse(1);measured_four=24;pulse(2);
        shelf.retained=5;tick();if(!locked)$fatal(1,"readback");
        if(pairs!=10000||plans!=2048||decisions!=2048||power!=672)$fatal(1,"coverage");
        $display("SHELF %0d %0d %0d %0d",pairs,plans,decisions,power);$finish;
    end
endmodule

// Deliberate negative control. Apply the public clocked output of an unsafe
// capacity-prefixed prompt to the existing PECAN local input pins.
module prefix_tb;
    reg clk=0,reset_n=0,stop=0,local_valid=0,local_halt=0,local_fault=0;
    reg [8:0] local_piece=0;
    reg [1:0] panel=0;
    wire ready,execute,credit,ask,spend,display,locked;
    wire [15:0] seat;
    wire [2:0] phase;
    reg [8:0] vectors[0:33];
    integer i,t,hits,seals;
    pecan_local gate(.*);
    task tick;
        begin #1;if(spend)seals=seals+1;
          clk=1;#1;if(display)hits=hits+1;clk=0;#1;
          if(locked)$fatal(1,"gate fault");
        end
    endtask
    initial begin
        $readmemh("vectors.mem",vectors);
        for(i=0;i<2;i=i+1)begin
            hits=0;seals=0;reset_n=0;tick();reset_n=1;tick();
            panel=2;tick();panel=0;tick();if(!credit)$fatal(1,"grant");
            local_valid=1;
            for(t=1;t<=vectors[17*i];t=t+1)begin
                local_piece=vectors[17*i+t];tick();
            end
            local_valid=0;local_halt=1;tick();local_halt=0;repeat(7)tick();
            if(hits!=seals || hits>1 || !ready || credit)$fatal(1,"release");
            $display("PREFIX %0d %0d %0d",i,seals,hits);
        end
        $finish;
    end
endmodule
