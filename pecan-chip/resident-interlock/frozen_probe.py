"""Hold the existing timed reader clock low while an independent witness samples the pins."""
from ceiling_root import *
from ceiling_run import fixture
from ink_cases import first,lead
from seven_run import vectors,digest
def insert():
    s=change(fixture(),"    reg [1:0] held;","""    reg [1:0] held;
    integer e,pause,control,watch,initial_pin,kept_word;
    reg [95:0] history;""")
    return change(s,"                    #2;live=owner_live;", """                    // All intervals below occur while the reader clock is low.
                    if((t%9)/3==0)pause=44;
                    else if((t%9)/3==1)pause=45;
                    else pause=46;
                    control=t%3;
                    if(i==pause)begin
                        #3;
                        if(clk!==0)$fatal(1,"clock");
                        initial_pin=effects;kept_word=raw;
                        watch=0;history=0;
                        for(e=0;e<96;e=e+1)begin
                            if(control==1 && e==20)owner_live=0;
                            if(control==1 && e==40)owner_live=1;
                            if(control==2 && e==20)main_ok=0;
                            #4;
                            history[e]=|effects;
                            if(|effects)watch=watch+1;
                            if(raw!==kept_word || clk!==0)$fatal(1,"bank or clock advanced");
                        end
                        $display("freeze %0d %0d %0d %0d %0d %0d %0d %024h",t,i,control,initial_pin,effects,watch,raw,history);
                        main_ok=1;owner_live=1;#2;
                    end
                    #2;live=owner_live;""")
def inputs():
    return vectors([("held",str(i),first(7,1+(i//9)),None,False) for i in range(18)])
def parse(s):
    records=[];finished=[]
    for row in s.splitlines():
        f=row.split()
        if f and f[0]=="freeze":
            idx,where,control,first_pin,last_pin,high,bank=map(int,f[1:8])
            target=1 if idx<9 else 8
            expected=(20 if control==2 else 96) if where==45 else 0
            need(idx==len(records) and where==44+(idx%9)//3 and control==idx%3,"coverage")
            need(first_pin==(target if where==45 else 0) and last_pin==(target if expected==96 else 0),(idx,f))
            need(high==expected and int(f[8],16)==(1<<expected)-1 and bank==(15 if idx<9 else 113),f)
            records.append(dict(edge=where,action=target,stop=control,pin_before=first_pin,pin_after=last_pin,samples=high,bank=bank))
        if f and f[0]=="result":
            tid,votes,pulses,seals,final,starts,mask,t1,t2,prefix=map(int,f[1:])
            q=records[tid]
            want=q["edge"]>44 or q["stop"]==0
            need(starts==want and mask==q["action"]*want and t1==(44 if want else -1),(tid,f))
            need(votes==1 and pulses==4 and seals==1 and final==q["bank"],"seal")
            finished.append(dict(start_at=t1,count=starts))
    need(len(finished)==len(records)==18,"end")
    return [dict(**q,**z) for q,z in zip(records,finished)]
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="frozen-") as wd:
        d=Path(wd);files=assemble(d)+["observer.sv"]
        (d/"observer.sv").write_text(insert());(d/"commands.txt").write_text(inputs())
        execute(d,"iverilog","-g2012","-s","ink_trial","-o","sim",*files)
        s=execute(d,"vvp","sim");(out/"pins.txt").write_text(s)
        report=parse(s)
        save(out/"samples.json",dict(inputs=pins(d,files+["commands.txt"]),records=report))
        for q in report[:9]:print(q["edge"],q["stop"],q["samples"],q["start_at"],q["bank"])
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
