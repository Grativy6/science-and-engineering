// Private PECAN study. Fixed local data types and actual destinations.
// A model can post a named request. Only the independent owner panel can
// enroll, edit, forget or confirm. No application-facing read/label port.
module librarian(
    input wire clk,reset_n,stop,
    input wire request,input wire [2:0] requested_tool,
    input wire [2:0] panel,input wire [2:0] confirmed_tool,
    input wire [3:0] id,input wire [9:0] value,input wire [5:0] rights,
    input wire [2:0] verified_capacity,
    input wire [159:0] records,input wire nv_done,
    output wire write_nv,output wire [3:0] address,output wire [15:0] data,
    output wire ready,pending,output wire [2:0] named_tool,
    output wire held,output wire [5:0] pulse,output wire [239:0] ports,
    output reg [2:0] phase
);
    // Panel 0 release, 1 confirm named tool, 2 cancel, 3 enroll/replace,
    // 4 replace permission mask, 5 forget. 6 and 7 reserved.
    localparam RELEASE=0,IDLE=1,CONFIRMED=2,WAIT=3,COMMIT=4,WRITE=5,VERIFY=6,FAULT=7;
    reg [2:0] job;
    reg [3:0] addr;
    reg [15:0] next;
    reg arm;
    wire [9:0] required;
    wire [5:0] policy;
    wire eligible;
    library_policy check_access(records,job,required,policy,eligible);
    wire [15:0] previous=id<10 ? records[16*id+:16]:16'b0;
    // Slot 0 can be sourced only from the independent checked tray shelf.
    wire [9:0] incoming=id==0 ? {7'd0,verified_capacity} : value;
    wire incoming_ok,previous_ok;
    wire [5:0] possible,old_possible;
    fact_type new_kind(id,incoming,incoming_ok,possible);
    fact_type old_kind(id,previous[9:0]-10'd1,previous_ok,old_possible);
    wire edit=arm && (phase==IDLE || phase==WAIT || phase==COMMIT) &&
              (panel==3 || panel==4 || panel==5);
    wire store=(panel==3 && incoming_ok) ||
               (panel==4 && previous_ok && previous[9:0]!=0 && !(|(rights & ~old_possible))) ||
               (panel==5 && id<10);
    wire [15:0] body=panel==3 ? {6'b0,incoming+10'd1} :
                     panel==4 ? {rights,previous[9:0]} : 16'd0;
    assign write_nv=reset_n && phase==WRITE;
    assign address=write_nv?addr:4'b0;
    assign data=write_nv?next:16'b0;
    assign ready=reset_n && !stop && phase==IDLE;
    assign pending=reset_n && !stop && phase==WAIT;
    assign named_tool=pending?job:3'd7;
    assign held=reset_n && phase==FAULT;
    // An edit wins even at the output edge. Drop outstanding requests on
    // every edit, including replacements that happen to write identical bits.
    wire go=reset_n && !stop && phase==COMMIT && panel==0 && eligible;
    wire [39:0] answer;
    library_math arithmetic(records,required,go,job,answer);
    reg [5:0] strobes;
    reg [239:0] results;
    wire awake=reset_n && !stop;
    always @(posedge clk or negedge awake)begin
        if(!awake)begin strobes<=0;results<=0;end
        else begin
            strobes<=0;results<=0;
            if(go)begin
                strobes[job]<=1;results[40*job+:40]<=answer;
            end
        end
    end
    assign pulse=awake?strobes:0;
    assign ports=awake?results:0;

    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin phase<=RELEASE;arm<=0;job<=7;addr<=0;next<=0;end
        else begin
            arm<=panel==0;
            if(phase==WRITE)begin
                if(nv_done)phase<=VERIFY;
            end else if(phase==VERIFY)begin
                if(records[16*addr+:16]==next)phase<=RELEASE;
                else phase<=FAULT;
            end else if(phase==FAULT)phase<=FAULT;
            else if(stop)begin phase<=RELEASE;job<=7;end
            else if(edit)begin
                job<=7;
                if(store)begin phase<=WRITE;addr<=id;next<=body;end
                else phase<=RELEASE;
            end else case(phase)
                RELEASE:if(panel==0 && !request)phase<=IDLE;
                IDLE:if(panel!=0)phase<=RELEASE;
                     else if(request && requested_tool<6)begin job<=requested_tool;phase<=WAIT;end
                WAIT:if(panel!=0)begin
                    if(arm && panel==1 && confirmed_tool==job)phase<=CONFIRMED;
                    else phase<=RELEASE;
                end
                CONFIRMED:if(panel==0)phase<=COMMIT;
                          else if(panel!=1 || confirmed_tool!=job)phase<=RELEASE;
                COMMIT:begin phase<=RELEASE;job<=7;end
                default:phase<=FAULT;
            endcase
        end
    end
endmodule

// Retention wrapper. On a simulated cut the old or new word survives.
// The array itself is internal. No query returns source words.
module fact_library(
    input wire clk,reset_n,stop,request,
    input wire [2:0] requested_tool,panel,confirmed_tool,
    input wire [3:0] id,input wire [9:0] value,input wire [5:0] rights,
    input wire [2:0] verified_capacity,input wire nv_done,
    output wire ready,pending,held,output wire [2:0] named_tool,
    output wire [5:0] pulse,output wire [239:0] ports
);
    reg [159:0] records;
    initial records=0;
    wire write_nv;
    wire [3:0] address;
    wire [15:0] data;
    wire [2:0] phase;
    librarian owner(.*);
    always @(posedge clk)if(write_nv && nv_done)records[16*address+:16]<=data;
endmodule
