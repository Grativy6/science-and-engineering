// Authority side of a physically dedicated resident port. The model loader,
// enrollment panel and their private wiring are trust assumptions.
// 00 quiet, 01 amber request, 10 another action, 11 malformed.
module ember_port #(parameter [7:0] DEVICE=8'hd9, RESIDENT=8'he1)(
    input wire main_ok,owner_live,verified_local,changed,approve,
    input wire [7:0] enrolled,measured_resident,approved_load,live_load,
    input wire [1:0] intent,
    output wire neutral,attempt,asks,local_ok
);
    assign neutral=!approve && intent==0;
    assign attempt=!neutral;
    assign asks=approve && intent==2'b01;
    assign local_ok=main_ok && owner_live && verified_local && !changed &&
        enrolled==DEVICE && measured_resident==RESIDENT && approved_load==live_load;
endmodule

// This is the comparison port in isolation. Only counting this circuit
// omits all replay, transactional, ownership and physical obligations.
module resident_compare #(parameter [7:0] RESIDENT=8'he1)(
    input wire [7:0] measured_resident,input wire verified_local,
    input wire [1:0] intent,output wire resident_ok,asks
);
    assign resident_ok=verified_local && measured_resident==RESIDENT;
    assign asks=intent==2'b01;
endmodule
