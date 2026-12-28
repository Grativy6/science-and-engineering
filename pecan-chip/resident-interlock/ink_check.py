"""All readout words, both order counterexamples and mapped recovery decoders."""
from pathlib import Path
import sys,json,re,tempfile
from collections import Counter
from echo_build import HERE,execute,sha,prepare,save,need
from ink_codes import ROOT,audit,inspect,path,masks
TEST="""module check_words;
    reg [4:0] raw;
    wire [1:0] recipient;
    wire unmoved,partial,complete,impossible;
    ink_read test(.*);
    integer i;
    initial begin
        for(i=0;i<32;i=i+1)begin
            raw=i;#1;
            $display("sense %0d %0d %0d %0d %0d %0d",raw,recipient,unmoved,partial,complete,impossible);
        end
        $finish;
    end
endmodule
"""
def judge(s):
    rows=[]
    for l in s.splitlines():
        if not l.startswith("sense "):continue
        q,*v=map(int,l.split()[1:])
        need(q==len(rows),q)
        choices=[]
        for label,seq in ((1,[0,2,6,7]),(2,[0,8,24,25])):
            for order,word in enumerate(seq):
                if (word^q).bit_count()<=1:choices.append((label if order else 0,order))
        possible={p[0] for p in choices}
        expected=[int(possible=={1})+2*int(possible=={2}),int(0 in possible),
                   int(any(0<o<3 for _,o in choices)),int(any(o==3 for _,o in choices)),int(not choices)]
        need(v==expected,(q,v,expected))
        rows.append(v)
    need(len(rows)==32,"word range")
    for n,tag in ((7,1),(25,2)):
        for change in masks(5):need(rows[n^change][0]==tag,"uncorrected recipient")
    need(rows[7]==[1,0,1,1,0] and rows[25]==[2,0,1,1,0],"final uncertainty")
    return rows
def main(out):
    out.mkdir();pred=audit()
    need(pred==json.loads((ROOT/"codes.json").read_bytes()),"combinatorial history")
    with tempfile.TemporaryDirectory(prefix="receipt-logic-") as wd:
        d=Path(wd);prepare(d,[HERE/"ink_read.sv"])
        (d/"check.sv").write_text(TEST)
        execute(d,"iverilog","-g2012","-s","check_words","-o","sim","ink_read.sv","check.sv")
        s=execute(d,"vvp","sim");rows=judge(s)
        (out/"words.txt").write_text(s)
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        records=[]
        for top in ("ink_read","ink_who"):
            ys=f"""read_verilog -sv ink_read.sv
synth -top {top} -flatten -noabc -nofsm
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
            report=execute(d,"yosys","-Q","-T","-p",ys)
            m=json.loads((d/"mapped.json").read_bytes())["modules"][top]
            counts=Counter(c["type"] for c in m["cells"].values())
            need(not any(n.startswith(("DFF","$","LAT")) for n in counts),top)
            area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",report)[1])
            body=TEST if top=="ink_read" else TEST.replace("ink_read test","ink_who test").replace(
                "raw,recipient,unmoved,partial,complete,impossible","raw,recipient,0,0,0,0")
            (d/"gatebench.sv").write_text(body)
            execute(d,"iverilog","-g2012","-s","check_words","-o","sim","gates.v","models.v","gatebench.sv")
            gate=execute(d,"vvp","sim");(out/(top+".txt")).write_text(gate)
            if top=="ink_read":need(judge(gate)==rows,"netlist")
            else:need([int(x.split()[2]) for x in gate.splitlines() if x.startswith("sense ")]==[x[0] for x in rows],"recipient")
            print(top,sum(counts.values()),area,flush=True)
            records.append(dict(name=top,cells=sum(counts.values()),area=area,script=ys,gate=sha(d/"gates.v")))
        save(out/"readout.json",dict(source=sha(d/"ink_read.sv"),codes=sha(ROOT/"codes.json"),rows=rows,records=records,
                  abc=sha(d/"usr/bin/berkeley-abc"),library=sha(d/"cells.lib")))
        print("PASS all 32 words, two mapped decoders, 109963 ordered pairs and endpoint neighborhoods")
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
