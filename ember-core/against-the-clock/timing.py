"""Edge-resolved OpenSTA run for a physically unplaced standard-cell netlist."""
from pathlib import Path
import argparse,subprocess as sp,json,os,re,sys,resource,time,hashlib

def require(cond,msg):
    if not cond:raise ValueError(msg)


def sdc(period,rate,wires=True,unit=False):
    clocks=f"""create_clock -name I -period {period:.6f} -waveform {{0.0 {period/2:.6f}}} [get_ports clk]
"""
    if rate==4:
        clocks+=f"""create_clock -name Q -period {period:.6f} -waveform {{{period/4:.6f} {3*period/4:.6f}}} [get_ports quad]
"""
    clocks+="set_clock_transition 0.020 [all_clocks]\n"
    if wires:clocks+="set_wire_load_model -name 5K_hvratio_1_1\n"
    if not unit:
        clocks+="""
# Ideal clocks. External synchronous fixture, timing in ns, capacitance in fF.
set ports {}
foreach p [all_inputs] {
    if {[get_name $p] ni {clk quad}} {lappend ports $p}
}
set_input_transition 0.030 $ports
set_input_delay -clock I -max 0.200 $ports
set_input_delay -clock I -min 0.100 $ports
set_case_analysis 1 [get_ports reset_n]
set_load 5.0 [all_outputs]
set_output_delay -clock I -max 0.200 [all_outputs]
set_output_delay -clock I -min 0.000 [all_outputs]
"""
    return clocks


def checks(rate,pairs=True,check=False,detail=True):
    t="""report_clock_properties
foreach c [all_clocks] {
    puts "BANK [get_name $c] [llength [all_registers -rise_clock $c -cells]] [llength [all_registers -fall_clock $c -cells]]"
}
puts "CELLS [llength [get_cells *]]"
"""
    if check:
        t+="""
puts "BEGIN CHECK"
check_setup -verbose -no_clock -unconstrained_endpoints -multiple_clock -loops
puts "END CHECK"
"""
    if pairs:
        clocks="I Q" if rate==4 else "I"
        t+="""
foreach a {CLOCKS} { foreach x {rise fall} {
 foreach b {CLOCKS} { foreach y {rise fall} {
    puts "PAIR $a $x $b $y"
    report_checks -${x}_from [get_clocks $a] -${y}_to [get_clocks $b] -path_delay max -group_count 1 -format summary -digits 6 -no_line_splits
 } }
}}
puts "PAIR_END"
""".replace("CLOCKS",clocks)
    t+="""
foreach side {max min} {
    puts "TOTAL $side"
    report_checks -path_delay $side -sort_by_slack -group_count 1 -format summary -digits 6 -no_line_splits
}
puts "TOTAL_END"
"""
    if detail:
        t+="""
puts "START_DETAIL"
report_checks -path_delay max -sort_by_slack -group_count 1 -format full_clock -fields {slew capacitance} -digits 6 -no_line_splits
puts "HOLD_DETAIL"
report_checks -path_delay min -sort_by_slack -group_count 1 -format full_clock -fields {slew capacitance} -digits 6 -no_line_splits
puts "END_DETAIL"
report_check_types -max_delay -min_delay -max_transition -min_pulse_width -min_period -recovery -removal -digits 6
puts "SLEW_START"
report_check_types -max_transition -all_violators -digits 6
puts "SLEW_STOP"
"""
    return t+'\nputs "STA_OK"\nexit\n'


def time_net(root,net,rate,period,label,pairs,check,detail,unit=False,wire=True):
    dst=net.parent
    lib=root/("cells.lib" if wire else "pin.lib")
    tcl=dst/(label+".tcl")
    script=f"read_liberty {lib}\nread_verilog {net.name}\nlink_design {'corners' if unit else 'first_light'}\n"+sdc(period,rate,wire,unit)+checks(rate,pairs,check,detail)
    if label in ("guard","margin","bracket_slow","bracket_fast","margin_pins"):
        script=script.replace("report_clock_properties","set_clock_uncertainty -setup 0.050 [all_clocks]\nset_clock_uncertainty -hold 0.050 [all_clocks]\nreport_clock_properties")
    tcl.write_text(script)
    env=dict(os.environ,HOME=str(dst))
    report=dst/(label+".rpt")
    start=time.monotonic()
    with report.open("w") as f:
        sp.run([os.environ.get("STA","sta"),"-no_init","-no_splash",tcl],cwd=dst,env=env,
               stdout=f,stderr=sp.STDOUT,check=True,timeout=1200)
    s=report.read_text(errors="replace")
    require("STA_OK" in s and not re.search(r'^Error[: ]',s,re.M),s[:700])
    def summary(block):
        a=re.findall(r"^\s*(\S+)\s+\([^)]+\)\s+(\S+)\s+\([^)]+\)\s+(-?\d+\.\d+)\s*$",block,re.M)
        require(a,block[:450])
        first,last,value=min(a,key=lambda row:float(row[-1]))
        return dict(start=first,end=last,slack=float(value))
    out={"period":period,"rate":rate,"model":"library" if wire else "pin-only"}
    out["banks"]={clock:[int(positive),int(negative)] for clock,positive,negative in re.findall(r"^BANK (\S+) (\d+) (\d+)",s,re.M)}
    if pairs:
        def phase(c,e):return (0 if c=="I" else 1)+(0 if e=="rise" else 2)
        paths=[]
        for a,x,b,y,z in re.findall(r"^PAIR (\w+) (\w+) (\w+) (\w+)\n([\s\S]+?)(?=^PAIR)",s,re.M):
            if "No paths found" in z:continue
            r=summary(z)
            gap=((phase(b,y)-phase(a,x))%4 or 4)/4
            r.update(launch=a+x,capture=b+y,fraction=gap,delay=period*gap-r["slack"],required=period-r["slack"]/gap)
            paths.append(r)
        require(paths,"no timed pairs")
        out.update(paths=paths,required=max(p["required"] for p in paths))
    for kind in ("max","min"):
        part=s.split("TOTAL "+kind+"\n")[1].split("TOTAL")[0]
        out[kind]=summary(part)
    if detail:
        slew=s.split("SLEW_START")[1].split("SLEW_STOP")[0]
        out["slew_fails"]=slew.count("VIOLATED")
    out["warnings"]=len(re.findall(r'^Warning',s,re.M))
    (dst/(label+".json")).write_text(json.dumps(out,indent=1))
    print(net.parent.name,label,"PASS",round(time.monotonic()-start,2),"s",out["banks"],out["max"],out["min"],out.get("required"),out["warnings"],flush=True)
    return out

def main():
    root=Path(sys.argv[1])
    bits,rate=map(int,sys.argv[2:4])
    net=root/f"{bits}x{rate}-plain"/os.environ.get("PECAN_NET","direct.v")
    style=sys.argv[4]
    if style=="unit":
        n=time_net(root,root/"four.v",4,10.0,"unit",True,False,True,True)
        require(len(n["paths"])==4 and all(p["fraction"]==.25 for p in n["paths"]),"phase control")
    else:
        period=float(sys.argv[5]) if len(sys.argv)>5 else 256.0
        time_net(root,net,rate,period,style,style not in ("pass","fail","hold","guard","raw","fast"),style in ("raw","sweep","pins"),style!="fail",wire=not style.startswith("pins"))

if __name__=="__main__":
    resource.setrlimit(resource.RLIMIT_AS,(11*1024**3,11*1024**3))
    main()
