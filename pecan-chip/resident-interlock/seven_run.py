"""Real cell histories with missing pulses, mixed attempts and independent observers."""
from seven_root import *
from ink_cases import cases,first,lead,order,route,DEFAULT,IN,unpack,bench
from ink_boundary import fixture as weakened
from ink_run import score,digest
from ink_size import gated
from copy import deepcopy
FIELDS=[(n,7 if n=="corrupt" else w) for n,w in IN]
def wide(s):
    return change(s,"reg [4:0] corrupt;","reg [6:0] corrupt;")
def normal(s):
    return wide(change(s,"(W==2?(effects==1?1:2):W==3?(effects==1?3:5):(effects==1?7:25))","(effects==1?15:113)"))
def vectors(items):
    lines=[]
    for i,(_,_,seq,_,keep) in enumerate(items):
        lines.append(f"{i} {len(seq)} {int(keep)}")
        for label,inputs in seq:
            value=0
            for name,width in FIELDS:
                x=inputs.get(name,DEFAULT.get(name,0))
                need(0<=x<1<<width,name)
                value=(value<<width)+x
            lines.append(f"{value:x}")
    return "\n".join(lines)+"\n"
def challenges():
    for r in (1,2):
        target=route(r);f=words(r);mate=3-r
        base=len(lead(r))+1
        # A missed mark can be hidden on EVERY subsequent clock. The
        # observer is free to make a different one-bit error even then.
        for idx in range(4):
            trial=first(7,r)
            error=f[idx]^f[idx+1]
            j=base+4*idx+1
            trial[j][1]["drop"]=1
            for _,p in trial[j+1:]:p["corrupt"]=error
            second=first(7,mate)
            for k,(_,p) in enumerate(second):p["corrupt"]=1<<(k%7)
            yield "miss",f"{r}/{idx}",trial+second,(f[-1]^error,1,target,f[-1]^error),True
        # The first saved mark is genuine, but is hidden as zero across
        # a second boot. Either person can now make the next approval.
        for person in (r,mate):
            old=first(7,r)[:base+2];remaining=f[1]
            second=first(7,person)
            for j,(_,p) in enumerate(second):
                if person!=r or j<=base+1:p["corrupt"]=remaining
            yield "restart",f"{r}/{person}",old+second,(remaining|words(person)[-1],1,route(person),remaining),True
        # A false final read at the last decision vetoes after durability.
        # The reverse case may have no effect even with the same record.
        s=first(7,r);s[base+16][1]["corrupt"]=1
        yield "after",str(r),s,(f[-1],0,0,-1),True
        # An actual prior cancellation beats a succession of false reads.
        s=first(7,r);s[base+1][1]["drop"]=1
        for _,p in s[base+2:]:p["corrupt"]=f[1]
        s[base+3][1]["pulse"]=r
        yield "veto",str(r),s,(f[-1]^f[1],0,0,-1),True
def connected_fixture():
    s=wide(weakened())
    s=change(s,"    reg [1:0] held;", """    wire [1:0] recovered[0:7];
    genvar g;
    generate for(g=0;g<8;g=g+1)begin: check_each
        seven_read external_read(raw^(7'b1<<g),recovered[g]);
    end endgenerate
    reg [1:0] released,named;
    integer j;
    reg [1:0] held;""")
    s=change(s,"raw=0;pending=0;","raw=0;pending=0;named=0;released=0;")
    s=change(s,"granted=granted+1;","granted=granted+1;named=named|(proposal==1?1:2);")
    s=change(s,"                    if(trace)$display","""                    if(|effects)begin
                        if(released!=0)$fatal(1,"duplicate");
                        released=effects==1?1:2;
                    end
                    for(j=0;j<8;j=j+1)begin
                        if(|(recovered[j]&~named))$fatal(1,"no owner");
                        if(released!=0 && recovered[j]!==released)$fatal(1,"wrong evidence");
                    end
                    if(trace)$display""")
    return s
def count_table(d):
    body="""module check;
    reg [6:0] raw;
    wire [1:0] recipient;
    seven_read reader(.*);
    integer j;
    initial begin
        for(j=0;j<128;j=j+1)begin
            raw=j;#1;$display("read %0d %0d",j,recipient);
        end
        $finish;
    end
endmodule
"""
    (d/"observer.sv").write_text(body)
    execute(d,"iverilog","-g2012","-s","check","-o","read","seven_read.sv","observer.sv")
    out=execute(d,"vvp","read")
    need([[int(a) for a in l.split()[1:]] for l in out.splitlines() if l.startswith("read ")]==
         [[j,who(j)] for j in range(128)],"observer")
    return out
def all_inputs():
    main=list(cases(7));more=list(challenges())
    return {"normal":(main,normal(bench())),"adjacent":(more,connected_fixture())}
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="ink-seven-") as tmp:
        d=Path(tmp);files=assemble(d)
        (out/"observer.txt").write_text(count_table(d))
        index={}
        for name,(trials,source) in all_inputs().items():
            stim=vectors(trials)
            (d/"commands.txt").write_text(stim);(d/"fixture.sv").write_text(source)
            execute(d,"iverilog","-g2012","-s","ink_trial","-Pink_trial.W=7","-o","sim",*files,"fixture.sv")
            log=execute(d,"vvp","sim",timeout=105)
            (out/(name+".txt")).write_text(log)
            groups,examples=score(log,7,0,trials,read_tolerance=int(name=="adjacent"))
            index[name]=dict(bench=digest(source),input=digest(stim),counts=groups,examples=len(examples))
            print(name,len(trials),groups.get("cut",groups.get("miss")),flush=True)
        save(out/"runs.json",dict(files=pins(d,files),results=index))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
