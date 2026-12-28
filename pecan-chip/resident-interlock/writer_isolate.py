"""Check the integrated reader with a smaller async clear cone.
The general review module still needs its command-change check. Only inside
writer_port is command provably idle after admission. Keep the baseline.
"""
from pathlib import Path
import tempfile,re,sys
from writer_root import HERE,ROOT,setup,change,execute,pins,save,sha,need
from writer_price import build
from writer_run import vectors,cases
UNWANTED="set_map journal button halted token_valid trap turn recipient token_id splice helper_piece sample_ok seen helper draft_a draft_b".split()
def specialized(d):
    # Identical review qualification, owner line, identity, scoped policy,
    # display and packet checks. Only remove the redundant command path
    # from the asynchronous post-vote owner clear. No change to hold_review.
    text=change((d/"hold_review.sv").read_text(),
        "wire intact_display=intact;",
        "wire intact_display=healthy && |(view & policy & ~withdraw) && (prepared_pair==displayed);")
    (d/"quiet_review.sv").write_text(change(text,"module hold_review #","module quiet_review #"))
    body=(d/"job.sv").read_text()
    # Keep job_map unchanged, emit a wrapper specialization next to it.
    body=change(body[body.index("module job_gate #"):],"module job_gate #","module quiet_job #")
    (d/"quiet_job.sv").write_text(change(body,"hold_review reader(","quiet_review reader("))
    core=change((d/"writer_port.sv").read_text(),"job_gate gate(","quiet_job gate(")
    (d/"quiet_port.sv").write_text(core)
    watched=change(core,"module writer_port #","module observed_port #")
    watched=change(watched,"output wire [1:0] leased","output wire [1:0] leased,output wire nonidle")
    watched=change(watched,"endmodule","assign nonidle=(phase==4 || phase==5) && command!=0;\nendmodule")
    (d/"observed.sv").write_text(watched)
    proof=change((HERE/"writer_proof.sv").read_text(),"writer_port second_reader(","wire nonidle;\n    observed_port second_reader(")
    (d/"paired.sv").write_text(change(proof,"(!same_pins || !draft_ok)","(!same_pins || !draft_ok || nonidle)"))
    return ["quiet_review.sv","quiet_job.sv","quiet_port.sv","observed.sv","paired.sv"]
def prove(d,out,allfiles):
    ys=f"""read_verilog -sv {' '.join(allfiles)}
chparam -set CONTROL 0 -set TEST 1 writer_proof
hierarchy -top writer_proof
proc; flatten; opt; memory; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols equality.aig"""
    execute(d,"yosys","-Q","-T","-p",ys)
    engine="read_aiger equality.aig; print_stats; pdr -T 45; print_status"
    log=execute(d,"./usr/bin/berkeley-abc","-c",engine,timeout=55)
    log=re.sub(r'\x1b\[[0-9;]*m','',log)
    (out/"equivalence.txt").write_text(log)
    need("Status = 1" in log and "Property proved" in log,log[-600:])
    print("PASS control pin equality and idle command throughout SEAL/VERIFY",flush=True)
    return dict(script=ys,engine=engine,aiger=sha(d/"equality.aig"))
def main(out,archive):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="quiet-arm-") as wd:
        d=Path(wd);files=setup(d);extra=specialized(d)
        proof=prove(d,out,files+extra[:2]+extra[3:])
        actual=[n for n in files if n!="writer_port.sv"]+extra[:3]
        (d/"writer.txt").write_text(vectors(list(cases())))
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        rows=[]
        for rev in (False,True):
            row=build(d,out,actual[::-1] if rev else actual,"writer_port",0,rev,archive)
            resets=row["connections"]["resets"]
            print("Remaining:",resets,flush=True)
            need(not set(resets).intersection(UNWANTED) and all(x in resets for x in ("owner_live","panel_ok","policy","withdraw","cancel_name","replace")),"clear cones")
            rows.append(row)
        save(out/"isolation.json",dict(inputs=pins(d,files+extra),proof=proof,library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"paths")
