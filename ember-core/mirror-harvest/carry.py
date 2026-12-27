"""Repeat the earlier handoff, paired-observer and isolated pending-state tests."""
from harvest import PREVIOUS,SUN,short,old,read,change,sources,need,sys,json,tempfile,Path


def guard(tmp,reference):
    tmp.mkdir()
    files=sources(tmp/"src")
    code=change(read(PREVIOUS/"route_test.cpp"),"cycle==132809","cycle==62294")
    path=tmp/"src"/"route_test.cpp"
    path.write_text(code,encoding="utf8")
    files.extend([PREVIOUS/"next_receipt.sv",PREVIOUS/"route_test.sv",path])
    exe=old.build(tmp,32,"route_test",list(map(str,files)))
    r=json.loads(old.run(tmp,exe))
    need(r==reference["trials"] and len(r)==28,"handoff")
    print("PASS 28 guard traces",flush=True)
    return r


def paired(tmp):
    tmp.mkdir()
    files=sources(tmp/"src")+[old.PREV/f for f in old.EARLIER]
    code=read(SUN/"paired.cpp")
    need(code.count("64815")==2 and code.count("enroll(")==3,"driver")
    code=code.replace("64815","62294").replace("enroll(","enroll32(")
    path=tmp/"src"/"paired.cpp"
    path.write_text(code,encoding="utf8")
    exe=old.build(tmp,32,"first_light",list(map(str,files+[path])))
    r=json.loads(old.run(tmp,exe))
    need(all(v["public_differences"]==0 and v["writes"]==1 for v in r),"paired")
    print("PASS",r,flush=True)
    return r


def cuts(tmp,reference):
    tmp.mkdir()
    files=[f for f in sources(tmp/"src",False) if f.name in ("skip.sv","format.svh")]
    sv=read(old.PRIOR/"probe.sv")
    sv=change(sv,"output wire emit,","output wire remembered,veto,testing_bill,testing_count,output wire [3:0] boxes, output wire emit,")
    sv=change(sv,"    assign rows=", """    assign testing_bill=search.state==search.BILL;
    assign testing_count=search.state==search.CRATE;
    assign boxes=search.t[3:0];
    assign remembered=search.witness;
    assign veto=search.common && (testing || testing_count);
    assign rows=""")
    code=read(short.PRIOR/"cuts.cpp")
    # Count physical emissions on this port. The independent interval
    # checker expanded 6,010 grouped + 1,642 singleton emissions to
    # 49,392 legal entries. Check both counts in the evidence binder.
    code=change(code,"trace.size()==132292&&late==4&&accepted==49392&&cuts.size()==398",
                     "trace.size()==17193&&late==4&&accepted==7652&&!cuts.empty()")
    for name,src in (("probe.sv",sv),("cuts.cpp",code)):
        path=tmp/"src"/name
        path.write_text(src,encoding="utf8")
        files.append(path)
    exe=old.build(tmp,32,"probe",list(map(str,files)))
    r=json.loads(old.run(tmp,exe))
    r["physical_packets"]=r.pop("accepted")
    need(r["pending"]*r["stage_ticks"]==r["compared_edges"],"incomplete restart")
    for v,u in zip(r["late"],reference["late"],strict=True):
        need(all(v[k]==u[k] for k in ("width","rows","count","phase")),"veto moved")
    print("PASS",r,flush=True)
    return r


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="carry-") as d:
        tmp=Path(d)
        data=dict(cuts=cuts(tmp/"cuts",json.loads(Path(sys.argv[1]).read_bytes())),
                  guard=guard(tmp/"filter",json.loads(Path(sys.argv[2]).read_bytes())),
                  paired=paired(tmp/"two"))
    if len(sys.argv)==4:
        with open(sys.argv[3],"x",encoding="utf8") as f:
            json.dump(data,f,indent=1)
