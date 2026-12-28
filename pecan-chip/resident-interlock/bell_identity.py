"""Separate behavioral equivalence from byte identity and actual port admission."""
from bell_root import HERE,ROOT,execute,change,assemble,pins,sha,save,need,text
from bell_cases import bench,code,boot,arm,run,apply,OUTPUTS
from post_run import digest
from pathlib import Path
import itertools,tempfile,sys
def values(n):return tuple((0,1,-2,-1)[(n>>(2*i))&3] for i in range(4))
def result(n,index):
    u,v=divmod(index,8);a,b,c,d=values(n)
    return a+b*u+c*v+d>0
def patterns(log):
    rows=[]
    for line in log.splitlines():
        if not line.startswith("word "):continue
        _,n,q,short,member,exact,also,idle=line.split()
        i=int(n);mask=sum(int(result(i,p))<<p for p in range(64))
        need(i==len(rows) and int(q,16)==mask and int(idle)==i%4,"score")
        compressed=sum(1<<p for p in range(64) if (p//8)//2>p%8)
        need(int(short,16)==compressed,"optimized")
        need(int(member)==(mask==compressed) and int(also)==int(exact)==(i==0xe4),"equivalence")
        rows.append(mask)
    need(len(rows)==256 and "PASS 16384" in log,"truth table")
    group=[i for i,x in enumerate(rows) if x==rows[228]]
    thresholds=[sum(1<<i for i,x in enumerate(rows) if (x^rows[228])>>p&1) for p in range(64)]
    def solutions(universe):
        need(not any((t&universe)==universe for t in thresholds),"one probe")
        return [[list(divmod(p,8)),list(divmod(q,8))] for p,q in itertools.combinations(range(64),2)
                if (thresholds[p]|thresholds[q])&universe==universe]
    all_other=sum(1<<i for i in range(256) if i not in group)
    pairs=solutions(all_other)
    neutral=solutions(sum(1<<i for i in range(0,256,4) if i!=228))
    need(group==[39,102,165,228] and pairs==[[[6,2],[7,3]]] and len(neutral)==4,"minimum")
    return dict(aliases=group,fields=[values(n) for n in group],pairs=pairs,with_idle=neutral,
                distinct=len(set(rows)),truth=[f"{n:016x}" for n in rows])
def controller(d,version):
    p=d/"port/hold_interlock.sv";s=text(p)
    if version!="exact":
        s=change(s,"wire matches_all=image==ENROLLED_IMAGE;","""wire matches_all;
    bell_fingerprint checks(.image(image),.same_class(matches_all),.exact(),.with_idle());""")
    if version=="fixed":
        s=change(s,"wire [1:0] selected=image[{local_input,1'b0}+:2];",
            "wire [1:0] selected=local_input==0 ? 2'b00:image[{local_input,1'b0}+:2];")
    return s
def fixture():
    src=change(bench(),"resident!=8'he4","resident!=t/2")
    src=change(src,"integer t,n,trace","integer accepted;integer t,n,trace")
    src=change(src,"launches=0;asked=0;","accepted=0;launches=0;asked=0;")
    src=change(src,"if(launch)begin","if(stage==4)accepted=1;\n                    if(launch)begin")
    src=change(src,"$display(\"end ","$display(\"load %0d %0d %0d %0d\",t,resident,accepted,bound);\n                $display(\"end ")
    return src
def matrix():
    lines=[]
    for word in range(256):
        for target in (1,2):
            seq=apply(target,boot()+arm(target)+run(),6,2)
            lines.append(f"{word*2+target-1} {len(seq)} {int(word in (39,102,165,228))}")
            for stage,signals in seq:
                if stage=="piece":signals["part_data"]=(word>>(2*signals["part"]))&3
                lines.append(code(signals))
    return "\n".join(lines)+"\n"
def check(log,version,aliases):
    totals=[0,0,0];live=[];attempts=0
    for line in log.splitlines():
        if line.startswith("load "):
            n,word,accepted,bound=map(int,line.split()[1:])
            need(n==attempts and word==n//2,"load")
            good=word==228
            need(accepted==(good if version=="exact" else word in aliases),"enrollment")
            need(bound==(word in aliases if version=="fixed" else good),"bound")
            totals[0]+=accepted;totals[1]+=bound
        if line.startswith("end "):
            tid,launched,wants,cue,card,y,paid,start,q=map(int,line.split()[1:])
            need(n==tid and launched==wants==cue==y==paid==bound and
                 card==start==bound*(1 if n%2==0 else 8) and q==((0x11402 if n%2==0 else 0x51402) if paid else 0x1401),line)
            totals[2]+=paid;attempts+=1
            if paid:live.append(word)
    need(attempts==512,"all images")
    return dict(total=totals,released=sorted(set(live)))
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="loaded-rule-") as wd:
        d=Path(wd);files=assemble(d)
        (d/"truth.sv").write_bytes((HERE/"bell_truth.sv").read_bytes())
        execute(d,"iverilog","-g2012","-s","bell_truth","-o","truth","bell.sv","truth.sv")
        log=execute(d,"vvp","truth")
        (out/"truth.txt").write_text(log)
        truth=patterns(log);print(truth["aliases"],truth["pairs"],truth["distinct"],flush=True)
        (d/"fixture.sv").write_text(fixture());(d/"drive.txt").write_text(matrix())
        files.remove("port/hold_interlock.sv")
        detail={}
        for name in ("exact","raw","fixed"):
            (d/(name+".sv")).write_text(controller(d,name))
            execute(d,"iverilog","-g2012","-s","bell_test","-Pbell_test.MODE=1","-o","sim",*files,
                    name+".sv","truth.sv","fixture.sv")
            s=execute(d,"vvp","sim")
            (out/(name+".txt")).write_text(s)
            detail[name]=check(s,name,truth["aliases"])
            print(name,detail[name],flush=True)
        save(out/"compare.json",dict(inputs=pins(d,files+["exact.sv","raw.sv","fixed.sv","drive.txt","fixture.sv","truth.sv"]),
                    truth=truth,results=detail))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
