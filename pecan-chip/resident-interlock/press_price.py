"""Map the reader with a qualified acceptance status and compare the clocked interface."""
from press_root import *
from edge_price import fixture,mounted,audit,project
from writer_price import fanout
from press_run import cases,vectors
import json,re
COMPARE=("old","local","reject_pause")
def top():
    # Keep the raw combinational precondition private. The mapped status
    # pulse means the vote is accepted on the enabled clock.
    x=change(mounted("island"),"parameter integer W=5","parameter integer W=7")
    return change(x,".vote(),",".vote(confirm),.confirm(),")
def trial():
    s=fixture("island")
    return change(s,"                    if(vote)begin","""                    if(confirm && !reader_step)$fatal(1,"raw preview");
                    if(i>0)$display("read %h",{assigned,can_assign,draft,ready,closed,load_write,bound,
                        confirm,show,event_out,program_bit,visible});
                    if(vote)begin""")
def sample(log):
    sel=[l[5:] for l in log.splitlines() if l.startswith("read ")]
    need(not any("x" in e or "z" in e for e in sel),"undefined status")
    return dict(sign=digest("\\n".join(sel)),rows=len(sel))
def main(out,source):
    out.mkdir()
    items=list(cases());v=vectors(items);record={};cost=[]
    for mode in COMPARE:
        with tempfile.TemporaryDirectory(prefix="press-price-") as tmp:
            d=Path(tmp);prepare(d,[]);fs=assemble(d,mode)+["visible.sv"]
            (d/"visible.sv").write_text(top());(d/"commands.txt").write_text(v);(d/"test.sv").write_text(trial())
            record[mode]=pins(d,fs+["commands.txt","test.sv"])
            execute(d,"iverilog","-g2012","-s","edge_trial","-o","first",*fs,"test.sv")
            rtl=execute(d,"vvp","first",timeout=82)
            expected=project(text(source/(mode+".txt")))
            if project(rtl)!=expected:
                for q0,q1 in zip(project(rtl),expected):
                    diff=[(i,a,b) for i,(a,b) in enumerate(zip(q0,q1)) if a!=b]
                    print("projection",len(q0),len(q1),len(diff),diff[:3],flush=True)
            need(project(rtl)==expected and "PASS 0 0 2476" in rtl,("project",mode,rtl[-90:]))
            seen=sample(rtl)
            need(seen["rows"]==sum(len(stim)-1 for _,_,stim,_ in items),"length")
            execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
            engine=sha(d/"usr/bin/berkeley-abc");lib=sha(d/"cells.lib")
            for rev in (False,True):
                ys=f"""read_verilog -sv {' '.join(fs[::-1] if rev else fs)}
chparam -set W 7 installed_ink
synth -top installed_ink -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json net.json
write_verilog -noattr net.v"""
                msg=execute(d,"yosys","-Q","-T","-p",ys)
                m=json.loads((d/"net.json").read_bytes())["modules"]["installed_ink"]
                area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",msg)[1])
                report=audit(m)
                need(not report["crossings"] and all(q["direct"] and q["flops"]==1 for q in report["lamps"]),"outlet")
                need(not ({"button","seen","reader_step","sample_ok","contact"} & set(report["clear_paths"])),"asynchronous path")
                reach=fanout(m,("helper","draft_a","draft_b","relay","back","suggestion","reader_step","sample_ok","button"))
                need(all(reach[n]==["draft"] for n in ("helper","draft_a","draft_b")),"draft")
                need(not any(reach[n] for n in ("relay","back","suggestion")),"board")
                need(all("confirm" in reach[n] for n in ("reader_step","sample_ok","button")),"acceptance")
                execute(d,"iverilog","-g2012","-s","edge_trial","-o","sim","models.v","net.v","test.sv")
                q=execute(d,"vvp","sim",timeout=106)
                now=sample(q)
                if now!=seen:
                    a=[k for k in q.splitlines() if k.startswith("read ")]
                    b=[k for k in rtl.splitlines() if k.startswith("read ")]
                    diff=[(i,p,g) for i,(p,g) in enumerate(zip(b,a)) if p!=g]
                    (out/(mode+"-difference.txt")).write_text(str(diff[:10]))
                    need(False,("status",len(diff),mode))
                need(project(q)==expected and "PASS 0 0 2476" in q,(mode,"pins"))
                count=dict(ff=sum(report["domains"].values()),cells=len(m["cells"]),area=area)
                print(mode,int(rev),count,seen["rows"],"sampled bus comparisons",flush=True)
                cost.append(dict(mode=mode,rev=rev,counts=count,projection=digest(json.dumps(expected)),
                    samples=now,ys=ys,net=sha(d/"net.v"),report=report,reach=reach))
    save(out/"result.json",dict(engine=engine,lib=lib,files=record,rows=cost))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"panels")
