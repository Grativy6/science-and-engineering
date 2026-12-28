// Independent one-hot schedule. One formal step per aligned link beat.
// Arbitrary symbols exercise the receiver. A second path carries a real
// encoded decision with up to one substituted bit per beat.
module rails_monitor #(parameter integer STYLE=0, TEST=0)(
    input wire beat,power,agree,supply,replace_one,which,level,
    input wire [1:0] incoming,
    output wire bad
);
    reg init=0;
    always @(posedge beat)init<=1;
    wire run=init && power;
    wire [1:0] phase,tx,fphase,hphase;
    wire [2:0] alarm,fa,ha;
    wire ok,allow_now,may,healthy,fo,ho;
    rails_tx tx0(beat,run,supply,agree,tx);
    rails_rx rx0(beat,run,incoming,allow_now,alarm,phase,ok);
    wire [1:0] forced= !replace_one ? tx : which ? {level,tx[0]} : {tx[1],level};
    rails_rx #(.STYLE(STYLE)) rxf(beat,run,forced,may,fa,fphase,fo);
    rails_rx rxh(beat,run,tx,healthy,ha,hphase,ho);
    reg [3:0] timecode=8;
    reg started=0,invalid=0,always_up=1;
    reg [1:0] accused=0;
    reg [3:0] ah=0,al=0,bh=0,bl=0;
    wire data=started && timecode[3];
    wire [1:0] blame=timecode[0] ? {incoming[1],~incoming[0]} :
                     timecode[1] ? {~incoming[1],incoming[0]} : 0;
    always @(posedge beat)begin
        if(!run)begin
            timecode<=8;started<=0;invalid<=0;accused<=0;always_up<=1;
            ah<=0;al<=0;bh<=0;bl<=0;
        end else begin
            timecode<={timecode[2:0],timecode[3]};
            started<=1;
            always_up<=always_up && supply;
            if(|blame || (data && (incoming==0 || incoming==3)))invalid<=1;
            accused<=accused|blame;
            ah<={ah[2:0],incoming[1]};al<={al[2:0],~incoming[1]};
            bh<={bh[2:0],incoming[0]};bl<={bl[2:0],~incoming[0]};
        end
    end
    wire envelope=ok!=(data && !invalid) || !timecode[phase] ||
        allow_now!=(data && !invalid && incoming==2) ||
        alarm!={invalid,accused} || (|alarm[1:0] && !alarm[2]) ||
        ((&ah || &al) && !alarm[1]) || ((&bh || &bl) && !alarm[0]);
    wire single=(tx!=1 && tx!=2) || !timecode[fphase] ||
        (may && (!data || !agree || !supply || tx!=2 || forced!=2 || |fa));
    wire clean=always_up && supply &&
        (|ha || healthy!=(data && agree) || !timecode[hphase] || ho!=data);
    assign bad=run && (
        TEST==0 ? (STYLE==0 ? envelope || clean || single : single) :
        TEST==1 ? healthy && data && agree && !replace_one && may :
        TEST==2 ? data && supply && !agree && forced==3 && may :
        TEST==3 ? data && supply && agree && replace_one && forced==tx && may && !fa :
        TEST==4 ? data && supply && !agree && forced==0 && !may && !fa :
        TEST==5 ? data && !agree && forced==3 && !may && !fa :
        TEST==6 ? |alarm[1:0] && !allow_now :
        TEST==7 ? data && supply && agree && incoming==2 && |alarm && !allow_now :
        1'b0);
endmodule
