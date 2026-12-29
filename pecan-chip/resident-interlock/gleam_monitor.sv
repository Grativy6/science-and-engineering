// Each formal step orders one change of the external event levels.
module gleam_history #(parameter integer TEST=0)(
    input wire power,input wire [1:0] driver,eye,output wire bad
);
    reg init=0,prev_run=0;
    reg [1:0] prior_eye=0,prior_driver=0,up=0,down=0,twice=0,started=0;
    wire run=init && power;
    wire [1:0] driven,seen,ended,repeat_seen;
    gleam_marks recorder(.*);
    wire [1:0] rise={2{prev_run}} & ~prior_eye & eye;
    wire [1:0] fall={2{prev_run}} & prior_eye & ~eye;
    wire [1:0] exp_on=up|rise;
    wire [1:0] exp_off=down|(fall & up);
    wire [1:0] exp_many=twice|(up & rise);
    wire [1:0] exp_drive=started|({2{prev_run}} & ~prior_driver & driver);
    always @($global_clock)begin
        init<=1;prev_run<=run;prior_eye<=eye;prior_driver<=driver;
        up<=run?exp_on:0;down<=run?exp_off:0;twice<=run?exp_many:0;
        started<=run?exp_drive:0;
    end
    wire wrong=seen!=exp_on || ended!=exp_off || repeat_seen!=exp_many || driven!=exp_drive;
    assign bad=run && (TEST==0?wrong:TEST==1?seen==1 && ended==1 && !eye && !repeat_seen:
                         repeat_seen==2 && ended==2);
endmodule

// The name may change immediately after the request. The receiver
// must use only the saved name and both actual presentations.
module gleam_exchange #(parameter integer TEST=0)(
    input wire clk,power,request,incoming,input wire [1:0] named,
    input wire [5:0] payload,output wire bad
);
    reg init=0;
    wire run=init && power;
    wire got,mail_error,confirmed,flip;
    wire [4:0] record;
    gleam_reader dut(.*);
    reg reserved=0,committed=0;
    reg [1:0] intended=0;
    reg [5:0] p1=0,p2=0;
    reg v1=0,v2=0;
    reg [4:0] old_record=0;
    always @(posedge clk)init<=1;
    always @(posedge clk or negedge run)begin
        if(!run)begin
            reserved<=0;committed<=0;v1<=0;v2<=0;
            intended<=0;p1<=0;p2<=0;old_record<=0;
        end
        else begin
            if(!reserved && request)begin intended<=named;reserved<=1;end
            committed<=got;old_record<=record;
            v2<=v1;v1<=incoming;p2<=p1;p1<=payload;
        end
    end
    wire joined=got && reserved && (intended==1 || intended==2) &&
        record[4:3]==intended && record[2:0]=={1'b0,intended};
    wire faulty=confirmed!=joined || (got && (!reserved || mail_error)) ||
        (committed && (!got || old_record!=record)) ||
        (got && !committed && (!v1 || !v2 || p1!=~p2 || !(^p2) || record!=p2[4:0]));
    assign bad=run && (TEST==0?faulty:TEST==1?confirmed && named!=intended :
                  TEST==2?got && !confirmed && record==9 && intended==2 :
                  committed && confirmed && !incoming);
endmodule

// A finite observation window but arbitrary detector patterns inside it.
// The driver starts in slot 5. The two samples of the completed record
// use separate reader edges after the last possible optical transition.
module gleam_path #(parameter integer TEST=0)(
    input wire second,input wire [1:0] offered,output wire bad
);
    reg [5:0] t=0;
    reg [1:0] name=1,any_eye=0;
    reg [3:0] runs=0,high_steps=0;
    reg earlier=0,at_clock=0;
    wire clk=t[2];
    wire run=t>=2;
    wire request=t>=3 && t<=4;
    wire [1:0] driver=t==5?name:0;
    wire [1:0] eye=t>=6 && t<=17 ? offered:0;
    wire [5:0] word;
    wire ready,got,mail_error,confirmed,flip;
    wire [4:0] record;
    gleam_sender tx(clk,run,request,got,flip,driver,eye,word,ready);
    gleam_reader rx(clk,run,request,name,ready,word,got,mail_error,record,flip,confirmed);
    always @($global_clock)begin
        if(t<52)t<=t+1'b1;
        if(t==1)name<=second?2:1;
        if(|eye)begin
            high_steps<=high_steps+1'b1;
            any_eye<=any_eye|eye;
            if(!earlier)runs<=runs+1'b1;
            if(t==11 || t==12)at_clock<=1;
        end
        earlier<=|eye;
    end
    wire expected=(any_eye==name && runs==1);
    wire result=!got || mail_error || confirmed!=expected || record[4:3]!=name;
    assign bad=(t==50) && (TEST==0 ? result :
        TEST==1 ? confirmed && name==1 && high_steps==1 && !at_clock :
        TEST==2 ? confirmed && name==2 && high_steps==1 && !at_clock :
        TEST==3 ? !confirmed && high_steps==1 && any_eye!=name :
        got && !confirmed && runs>1);
endmodule
