"""Static timing experiment on the last veto input and one decision flop."""
from pathlib import Path
import tempfile,os,sys,re,subprocess as sp,shutil,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"against-the-clock"))
import prepare

def need(x,why):
    if not x:raise ValueError(why)

def map_cells(work,R):
    for f in ("capture.sv","last_call.sv"):shutil.copyfile(HERE/f,work/f)
    script=f"""read_liberty -lib -ignore_miss_func cells.lib
read_verilog -sv last_call.sv capture.sv
chparam -set LAST {R} capture
synth -flatten -top capture -noabc
dfflibmap -liberty cells.lib
abc -exe {os.environ.get("ABC","berkeley-abc")} -liberty cells.lib
clean; check -assert
stat -liberty cells.lib
write_verilog -noattr -noexpr -nodec -nohex -simple-lhs mapped.v"""
    (work/"map.ys").write_text(script)
    sp.run(["yosys","-Q","-T","-q","-s","map.ys"],check=True,cwd=work)
    text=(work/"mapped.v").read_text()
    pin,=re.findall(r"DFFR_X1\s+(\w+)\s+\([^;]*?\.Q\(visible\)",text)
    return pin

def trial(work,d,T,lead,pin,name):
    # A rising veto is launched after the last falling edge.
    script=f"""read_liberty cells.lib
read_verilog mapped.v
link_design capture
create_clock -name I -period {T:.8f} -waveform {{0 {T/2:.8f}}} [get_ports clk]
set_clock_transition 0.020 [all_clocks]
set_clock_uncertainty -setup 0.050 [all_clocks]
set_clock_uncertainty -hold 0.050 [all_clocks]
set_wire_load_model -name 5K_hvratio_1_1
set_case_analysis 1 [get_ports reset_n]
set ports [get_ports {{issue eligible rights*}}]
set_input_delay -clock I -max 0.200 $ports
set_input_delay -clock I -min 0.100 $ports
set_input_delay -clock I -clock_fall -fall -max 0.200 [get_ports current_veto]
set_input_delay -clock I -clock_fall -rise -max {T/2-lead:.8f} [get_ports current_veto]
set_input_delay -clock I -clock_fall -min 0.100 [get_ports current_veto]
set_input_transition 0.030 $ports
set_input_transition 0.030 [get_ports current_veto]
set_load 5.0 [all_outputs]
set_output_delay -clock I -max 0.200 [all_outputs]
set_output_delay -clock I -min 0.000 [all_outputs]
puts CHECKS
check_setup -verbose -no_clock -unconstrained_endpoints -multiple_clock -loops
puts PATH
report_checks -rise_from [get_ports current_veto] -to [get_pins {pin}/D] -path_delay max -format full_clock -digits 6 -no_line_splits
puts GENERAL
report_checks -path_delay max -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
report_checks -path_delay min -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
puts ELECTRICAL
report_check_types -max_transition -all_violators -digits 6
puts DONE
exit
"""
    (d/(name+".tcl")).write_text(script)
    env=dict(os.environ,HOME=str(work))
    p=sp.run([os.environ.get("STA","sta"),"-no_init","-no_splash",d/(name+".tcl")],cwd=work,check=True,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,env=env)
    report=p.stdout
    (d/(name+".rpt")).write_text(report)
    need("DONE" in report and "Error" not in report and "Warning" not in report,report[:500])
    need(not report.split("CHECKS\n")[1].split("PATH\n")[0].strip(),"coverage")
    part=report.split("PATH\n")[1].split("GENERAL")[0]
    need("Startpoint: current_veto" in part and "Endpoint: "+pin in part,"wrong endpoint")
    slack=float(re.search(r"(-?[\d.]+)\s+slack \(",part)[1])
    vals=re.findall(r"(?m)^\S+\s+\([^\n]*?\)\s+\S+\s+\([^\n]*?\)\s+(-?[\d.]+)\s*$",report.split("GENERAL\n")[1])
    worst,hold=map(float,vals)
    need(hold>=0 and "VIOLATED" not in report.split("ELECTRICAL")[1],"hold or electrical")
    return dict(lead_ns=lead,slack_ns=slack,worst_setup_ns=worst,min_ns=hold)

def main(dest):
    dest.mkdir()
    prior=json.loads((HERE.parent/"on-the-wire/results.json").read_bytes())
    for row in prior:
        ref=row["cases"][0]
        R=ref['tick']
        need(ref['edges']==2 and R in (865,852),"prior")
        T=1000/ref["clock"]
        d=dest/str(R);d.mkdir()
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)/"model"
            prepare.setup(work,Path(sys.argv[2]))
            pin=map_cells(work,R)
            result=dict(period_ns=T,pin=pin)
            for f in ("map.ys","mapped.v"):shutil.copyfile(work/f,d/f)
            for name,lead in (("early",1.0),("late",0.05)):
                result[name]=trial(work,d,T,lead,pin,name)
            target=1-result["early"]["slack_ns"]
            result["lead_ns"]=target
            for name,lead in (("pass",target+.01),("miss",target-.01)):
                result[name]=trial(work,d,T,lead,pin,name)
            for name in ("early","late","pass","miss"):
                obs=result[name]
                need(abs(obs["lead_ns"]-obs['slack_ns']-target)<.00002,"shift")
                need((obs["slack_ns"]>0)==(obs["worst_setup_ns"]>0)==(name in ("early","pass")),"sign")
            (d/"results.json").write_text(json.dumps(result,indent=2)+"\n")
            print(R,result)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
