"""Generate independent period checks with identical constraints and duty cycles."""
import re,sys,json
from pathlib import Path
from read_times import parse
def set_period(s,t):
    def wave(m):
        return m[1]+f"{t:.8f} -waveform {{{t*float(m[3])/float(m[2]):.8f} {t*float(m[4])/float(m[2]):.8f}}}"
    return re.sub(r"(create_clock -name \S+ -period )([\d.]+) -waveform \{([\d.]+) ([\d.]+)\}",wave,s)
def prepare(d):
    b,r=map(int,d.name.split("-")[0].split("x"))
    s=(d/"extract.log").read_text()
    report=parse(s,b,r)
    for name,f in [("slow",1.005),("fast",.995)]:
        (d/(name+".sdc")).write_text(set_period((d/"clock.sdc").read_text(),report["need"]*f))
    print(b,r,"period",report["need"],"minimum",report["min_slack"],"electrical",len(report["electrical"]))
if __name__=="__main__":prepare(Path(sys.argv[1]))
