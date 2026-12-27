"""Recheck the compact tail and both optional nametag guards."""
from paths import old,sources,lane,read,change,sys,json,need,tempfile,Path
harvest=lane.harvest
short=harvest.short
BASE=harvest.PREVIOUS


def guard(tmp,bits,ref):
    tmp.mkdir()
    files=sources(bits,tmp/"src")
    driver=read(BASE/"route_test.cpp")
    if bits==33:
        driver=change(driver,"boot(unsigned id","boot(unsigned long long id")
        driver=change(driver,"339781956u","538170886u")
        driver=change(driver,"2413682474u","3839004782ULL")
    driver=change(driver,"cycle==132809","cycle=="+str(15583 if bits==32 else 14846))
    p=tmp/"src"/"route_test.cpp"
    p.write_text(driver,encoding="utf8")
    files.extend([BASE/"next_receipt.sv",BASE/"route_test.sv",p])
    exe=old.build(tmp,bits,"route_test",list(map(str,files)))
    r=json.loads(old.run(tmp,exe))
    need(r==ref and len(r)==28,"guard behavior")
    print("PASS 28 guard scenarios",bits,flush=True)
    return r


def cuts(tmp,reference):
    tmp.mkdir()
    files=[f for f in sources(32,tmp/"src",False) if f.name in ("skip.sv","format.svh")]
    sv=read(old.PRIOR/"probe.sv")
    sv=change(sv,"output wire emit,","output wire remembered,veto,testing_bill,testing_count,output wire [3:0] boxes, output wire emit,")
    sv=change(sv,"    assign rows=", """    assign testing_bill=search.state==search.BILL;
    assign testing_count=search.state==search.CRATE;
    assign boxes=search.t[3:0];
    assign remembered=search.witness;
    assign veto=search.common && (testing || testing_count);
    assign rows=""")
    sv=change(sv,"input wire clk,reset_n,run,","input wire clk,reset_n,run,late_group,")
    sv=change(sv,".run(run),",".run(run),.late_crate(late_group),")
    code=read(short.PRIOR/"cuts.cpp")
    code=change(code,"int main(){","int main(){int half;cin>>half;d.late_group=half;")
    # Count physical emissions on this port. The independent interval
    # checker expanded 6,010 grouped + 1,642 singleton emissions to
    # 49,392 legal entries. Check both counts in the evidence binder.
    code=change(code,"trace.size()==132292&&late==4&&accepted==49392&&cuts.size()==398",
                     "trace.size()==(half?13235:2871)&&!cuts.empty()")
    for name,src in (("probe.sv",sv),("cuts.cpp",code)):
        path=tmp/"src"/name
        path.write_text(src,encoding="utf8")
        files.append(path)
    exe=old.build(tmp,32,"probe",list(map(str,files)))
    halves=[json.loads(old.run(tmp,exe,data=str(index)+"\n")) for index in (0,1)]
    r=dict(late=halves[0]["late"]+halves[1]["late"],pending=sum(v["pending"] for v in halves),
           physical_packets=sum(v["accepted"] for v in halves),pieces=halves)
    need(r["pending"]==398 and r["physical_packets"]==7652,"split state coverage")
    for piece in halves:
        need(piece["pending"]*piece["stage_ticks"]==piece["compared_edges"],"incomplete restart")
    for v,u in zip(r["late"],reference["late"],strict=True):
        need(all(v[k]==u[k] for k in ("width","rows","count","phase")),"veto moved")
    print("PASS",r,flush=True)
    return r


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="fork-guard-") as d:
        tmp=Path(d)
        prior=json.loads(Path(sys.argv[1]).read_bytes())
        data=dict(cuts=cuts(tmp/"cuts",prior["cuts"]),
                  guard=[guard(tmp/str(b),b,prior["guard"][0]) for b in (32,33)])
    if len(sys.argv)==3:
        with open(sys.argv[2],"x",encoding="utf8") as f:
            json.dump(data,f,indent=1)
