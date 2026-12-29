// Ideal switch illustration of the NAND drawing. Separate from the library cost.
module socket_nand(input wire a,b,output wire value);
    supply1 supply_hi;
    supply0 ground;
    wire link;
    pmos top_left(value,supply_hi,a);
    pmos top_right(value,supply_hi,b);
    nmos upper(value,link,a);
    nmos lower(link,ground,b);
endmodule
module socket_switches;
    reg [2:0] p;
    wire inv,old_leg,new_leg,y,mux;
    socket_nand u0(p[2],p[2],inv);
    socket_nand u1(p[1],inv,old_leg);
    socket_nand u2(p[0],p[2],new_leg);
    socket_nand u3(old_leg,new_leg,y);
    socket_pick refgate(p[2],p[1],p[0],mux);
    integer i;
    initial for(i=0;i<8;i=i+1)begin
        p=i;#1;
        if(y!==mux || y!==(p[2]?p[0]:p[1]))$fatal(1,"switch model");
        $display("switch %b %b%b%b%b",p,inv,old_leg,new_leg,y);
    end
endmodule
