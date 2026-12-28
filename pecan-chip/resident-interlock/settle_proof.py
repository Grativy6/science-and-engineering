"""Event order and a single-step installed vote check. Prove the sensor interval separately."""
from settle_root import *
import re
TASKS=[(0,0),(0,1),(0,2),(0,7),(0,8),(4,3),(3,4),(2,5),(5,6),(6,4)]
def order(d,out,k,t):
    name=f"order-{k}-{t}"
    script=f"""read_verilog -formal -sv settle_guard.sv settle_order.sv
chparam -set KIND {k} -set TEST {t} settle_order
hierarchy -top settle_order
proc -norom; flatten; opt; check -assert; clk2fflogic; opt; techmap; opt; dffunmap; aigmap; opt_clean; setundef -anyseq; check -assert
write_aiger -zinit -symbols guard.aig"""
    execute(d,"yosys","-Q","-T","-p",script)
    c="read_aiger guard.aig; print_stats; "+("pdr -T 75" if t==0 else "bmc3 -F 90 -T 18")+"; print_status"
    s=execute(d,"./usr/bin/berkeley-abc","-c",c,timeout=95)
    s=re.sub(r'\x1b\[[0-9;]*m','',s);(out/(name+".txt")).write_text(s)
    frame=None
    if t==0:need("Property proved" in s and "Status = 1" in s,(name,s[-480:]))
    else:
        m=re.search("asserted in frame ([0-9]+)",s);need(m and "Status = 0" in s,(name,s[-480:]))
        frame=int(m[1])
    print(name,"proved" if not t else f"witness {frame}",flush=True)
    return dict(name=name,frame=frame,command=c,script=script,aig=sha(d/"guard.aig"))
def cut(d):
    x=text(d/"settled_reader.sv")
    header=x[:x.index(");")+2]
    header=change(header,"module settled_reader #","module vote_check #")
    return change(header,"    output wire settled,","    output wire violation,settled,")+"""
    settled_reader #(.KIND(KIND)) unit(.*);
    wire exact=(show==1 || show==8) && seen==show && optic_l==show && optic_r==show;
    wire bad_vote=vote && (!main_ok || !present || !reader_step || !settled || !pending ||
         !deliver || !at_press || !agree || !exact || !sample_ok || !(&optic_valid) ||
         groups[0]==groups[1] || !owner_live || !panel_ok || !ref_ok || !sensor_ok || duplicate);
    wire bad_program=(|program_bit) && (!agree || !settled || !at_press || !cmd_ready || !reader_step || !recorded || !known ||
         !unanimous || !matched || !separate || duplicate || quality!=7 ||
         card!=show || reports!={3{show}} || (card!=1 && card!=8));
    assign violation=bad_vote || bad_program;
endmodule
"""
def installed(d,out,fs,k):
    name=f"port-{k}"
    script=f"""read_verilog -sv {' '.join(fs)} cut.sv
chparam -set KIND {k} vote_check
hierarchy -top vote_check
proc -norom; flatten; opt; memory -nordff; opt; check -assert
async2sync; opt; techmap; opt; dffunmap; opt_clean; check -assert
sat -seq 1 -prove violation 0 -show violation,vote,show,seen,optic_l,optic_r,pending,at_press,agree,settled,program_bit"""
    log=execute(d,"yosys","-Q","-T","-p",script,timeout=65)
    s=log[log.rindex("Executing SAT pass"):];(out/(name+".txt")).write_text(s)
    want="model found: FAIL!" if k else "no model found: SUCCESS!"
    need(want in s,(name,s[-720:]))
    print(name,"proved" if k==0 else "prior counterexample")
    return dict(name=name,script=script,result=want)
def coverage():
    # If all sampled words equal R from p-C through p+C and an honest
    # channel copies the light at constant delay d, the observation at t+d
    # certifies physical t for each t from p-C to p. Units are arbitrary slots.
    c=20
    table=[]
    for delay in range(c+1):
        times=[t+delay for t in range(-c,1)]
        need(min(times)>=-c and max(times)<=c,"coverage")
        table.append((delay,min(times),max(times)))
    need(max(t+c+1 for t in range(-c,1))>c,"out of bounds")
    return table
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="waiting-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)
        (d/"settle_order.sv").write_bytes((HERE/"settle_order.sv").read_bytes())
        (d/"cut.sv").write_text(cut(d));(out/"cut.sv").write_text(cut(d))
        results=[order(d,out,*x) for x in TASKS]
        results.extend(installed(d,out,files,k) for k in (0,1))
        save(out/"proof.json",dict(inputs=pins(d,files+["settle_order.sv","cut.sv"]),
             abc=sha(d/"usr/bin/berkeley-abc"),checks=results,coverage=coverage()))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
