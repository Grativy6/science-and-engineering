// One physical bank per enrolled, single-use blink slot. W = 2, 3 or 5.
// The observer reads a copy after the fact. It has no path back in.
// FAULT 1-2 belong to the storage adapter. 3 ignores sampled display
// failure only during waits, to test the extended veto.
module ink_top #(parameter integer W=5,FAULT=0)(
    input wire clk,main_ok,present,part_valid,finish,replace,arm_key,turn,button,
    input wire [1:0] part,part_data,recipient,source,target,deny,
    input wire contact,sensor_ok,relay,input wire [2:0] u,v,
    input wire owner_live,panel_ok,sample_ok,
    input wire [5:0] policy,withdraw,seen,
    input wire [7:0] enrolled,approved_load,input wire [12:0] tag,
    input wire helper,input wire [7:0] draft_a,draft_b,
    input wire set_map,back,input wire [1:0] work,meal,cancel_name,suggestion,
    input wire [W-1:0] reading,input wire readable,occupied,cmd_ready,ack,
    output wire [W-1:0] program_bit,
    output wire [1:0] assigned,ticket,output wire can_assign,
    output wire [7:0] draft,resident,
    output wire ready,wr,closed,load_write,bound,confirm,
    output wire [18:0] update,journal,output wire [5:0] effects,proposal,show,
    output wire [2:0] event_out,stage,phase,situation,flow,
    output wire listening,notice,launch,wants,send_cue,
    output wire seal_done,durable,open_seen,target_b,
    output wire [3:0] storage_stage,output wire [1:0] step
);
    wire run=main_ok && present;
    wire sealing=phase==4;
    wire keep_report=sample_ok || (FAULT==3 && sealing && !seal_done);
    local_bell reader(.main_ok(run),.sample_ok(keep_report),.*);
    ink_store #(.W(W),.FAULT(FAULT)) slot(.request(wr),.*);
endmodule
