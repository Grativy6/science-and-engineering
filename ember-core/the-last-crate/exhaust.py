"""Audit the compact crate tail with Skip Ahead's original unpruned product."""
import json, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
SKIP=HERE.parent/"skip-ahead"
sys.path.insert(0,str(HERE.parent/"first-light"))
from build import build,run,need

# Add read-only instrumentation to the old comparison. Never drive the chip
# with the expected answer or an arrangement.
def instrument(folder):
    src=folder/"source"
    src.mkdir()
    sv=(SKIP/"probe.sv").read_text(encoding="utf8")
    sv=sv.replace("output wire emit,","output wire remembered,veto,testing_bill,testing_count,output wire [3:0] boxes,\n    output wire emit,")
    sv=sv.replace("    assign rows=", """    assign testing_bill=search.state==search.BILL;
    assign testing_count=search.state==search.CRATE;
    assign boxes=search.t[3:0];
    assign remembered=search.witness;
    assign veto=search.common && (testing || testing_count);
    assign rows=""")
    cpp=(SKIP/"enumerate.cpp").read_text(encoding="utf8")
    cpp=cpp.replace("int ticks=0,", "int later_counts=0,billing_ticks=0,reversals=0; int ticks=0,")
    cpp=cpp.replace("phases+=d.checking;", """phases+=d.checking;
        later_counts+=d.testing_count;
        billing_ticks+=d.testing_bill;
        if(d.veto && d.remembered){
            need(!d.emit,"emission at late veto");
            reversals++;
        }
        need(!d.testing || !d.remembered,"witness crossed arrangement");
        need(!d.run || d.boxes<=9,"crate bound");""")
    cpp=cpp.replace('<<hardware.ticks',r'''<<hardware.ticks<<",\"additional_counts\":"<<hardware.later_counts
        <<",\"base_ticks\":"<<hardware.billing_ticks<<",\"late_veto\":"<<hardware.reversals''')
    (src/"probe.sv").write_text(sv,encoding="utf8")
    (src/"enumerate.cpp").write_text(cpp,encoding="utf8")
    return [HERE.parent/"first-light"/"format.svh",HERE/"closing.sv",src/"probe.sv",src/"enumerate.cpp"]


def check():
    with tempfile.TemporaryDirectory(prefix="last-crate-oracle-") as td:
        tmp=Path(td)
        unit=build(tmp,32,"probe",list(map(str,instrument(tmp))))
        r=json.loads(run(tmp,unit))
    need((r["phases"],r["groups"],r["totals"]["tested"],r["totals"]["emitted"])==
         (54642,21574,68816,49392),"coverage")
    need(r["ticks"]==768+720+r["phases"]+r["totals"]["tested"]+r["additional_counts"]+r["base_ticks"],"accounting")
    need(r["late_veto"]==4,"premature commitments")
    print("PASS",r["totals"],"ticks",r["ticks"],"later counts",r["additional_counts"],
          "invoices",r["base_ticks"],"withdrawn witnesses",r["late_veto"],flush=True)
    return r


if __name__=="__main__":
    result=check()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(result,f,indent=1)
