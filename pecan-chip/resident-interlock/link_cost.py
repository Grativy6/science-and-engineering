"""Separate sender and controller mapping. Keep the return-link cut explicit."""
from pathlib import Path
from review_sources import HERE,BASE,prepare,tap,execute,sha,need,save
from collections import Counter
import re,json,tempfile,sys

def receiver(d):
    original=(d/"review.sv").read_text()
    head=original[original.index("module review #"):original.index(");")+2]
    need("input wire [5:0] policy,withdraw,seen," in head,"review ports")
    head=head.replace("module review #(parameter integer CLOCKS","module receiver #(parameter integer CODE=0, CLOCKS")
    head=head.replace("input wire [5:0] policy,withdraw,seen,","""input wire [5:0] policy,withdraw,
    input wire [(CODE==1?2:CODE==2?1:5):0] packet,""")
    tail="""
    wire [5:0] seen;
    generate if(CODE==1) begin
        panel_decode decode(.symbol(packet),.seen(seen));
    end else if(CODE==2) begin
        panel_classify decode(.symbol(packet),.reference(show),.seen(seen));
    end else begin assign seen=packet; end endgenerate
    review #(.CLOCKS(CLOCKS),.STYLE(STYLE),.FAULT(FAULT)) controller(.*);
endmodule
"""
    (d/"receiver.sv").write_text(head+tail)
def mapping(d,files,mod,code,shuffle):
    names=files if not shuffle else list(reversed(files))
    ys="read_verilog -sv "+" ".join(names)+"\n"
    if mod=="receiver":ys+=f"chparam -set CODE {code} receiver\n"
    log=execute(d,"yosys","-Q","-T","-p",ys+f"""synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json""")
    m=json.loads((d/"mapped.json").read_bytes())["modules"][mod]
    if mod=="receiver":need(len(m["ports"]["packet"]["bits"])==[6,3,2][code],"interface")
    parts=Counter(v["type"] for v in m["cells"].values());need(not any(k.startswith("$") for k in parts),"unmapped")
    return dict(area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",log)[1]),
                cells=sum(parts.values()),ff=sum(n for k,n in parts.items() if k.startswith("DFF")))
def main(out):
    rows=[]
    with tempfile.TemporaryDirectory(prefix="review-size-") as wd:
        d=Path(wd)
        prepare(d,BASE+[HERE/"panel_link.sv"])
        files=tap(d)+["panel_link.sv","receiver.sv"]
        receiver(d)
        for shuffle in (False,True):
            for code,mod in enumerate((None,"panel_encode","panel_compare")):
                tx=mapping(d,files,mod,code,shuffle) if mod else dict(cells=0,area=0,ff=0)
                rx=mapping(d,files,"receiver",code,shuffle)
                total={key:round(tx[key]+rx[key],3) for key in tx}
                rows.append(dict(reversed=shuffle,width=[6,3,2][code],tx=tx,rx=rx,total=total))
                print(rows[-1],flush=True)
        save(out,dict(inputs={k:sha(d/k) for k in files},costs=rows))
if __name__=="__main__":main(Path(sys.argv[1]))
