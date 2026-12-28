"""Reuse the fully clocked synthetic engine. Compare two owner histories on one run."""
from post_root import HERE,ROOT,assemble,change,execute,pins,save,sha,need,text
from pathlib import Path
from bank_joint import CARD
import pair_build,json,sys,tempfile,subprocess as sp
def sources(d):
    files=pair_build.prepare(d)
    alt=d/"gen";alt.mkdir()
    paths=assemble(alt)
    for n in paths:
        if n.startswith("port/"):need(sha(alt/n)==sha(d/n),n)
        else:
            (d/n).write_bytes((alt/n).read_bytes());files.append(n)
    p=d/"bank_joint.sv";s=text(p)
    s=change(s,"module bank_joint(","""module bank_joint(
    input wire arm_key,notice,stop_late,input wire [18:0] other_journal,
    output wire [18:0] update_b,output wire [2:0] post_a,post_b,
    output wire [5:0] shown_b,effect_b,proposal_b,
    output wire [7:0] draft_b_pin,
    output wire confirm_b,write_b,reset_b,match_b,launch_b,submit_b,""")
    s=change(s,"    writer_port gate(.*);","""    wire [1:0] deny=stop_late?1:0;
    wire [1:0] target=1,source=1,report=1;
    wire reported_notice=notice;
    wire [1:0] ticket;
    post_writer gate(.situation(post_a),.*);
    // Second history. A direct refusal coincides with an invitation to
    // a different actor. The second helper suggests asking anyway.
    post_writer refused(.source(2'd2),.deny(deny | {1'b0,arm_key}),
        .journal(other_journal),.update(update_b),.situation(post_b),
        .draft(draft_b_pin),.helper(!helper),.ticket(),.can_assign(),.assigned(),
        .resident(),.ready(),.wr(write_b),.closed(),.load_write(),.bound(),
        .effects(effect_b),.proposal(proposal_b),.show(shown_b),.seen(shown_b),
        .event_out(),.stage(),.phase(),.flow(),.confirm(confirm_b),
        .writer_reset_n(reset_b),.launch(launch_b),.match_card(match_b),
        .submit_cue(submit_b),.leased(),.*);""")
    p.write_bytes(s.encode())
    cpp=text(HERE/"bank_joint.cpp");cpp=cpp[cpp.index('#include'):cpp.index("static void prime(")]
    cpp=cpp[:cpp.index("static uint32_t& first(")]+cpp[cpp.index("static void save("):]
    (d/"compare.cpp").write_bytes((cpp+text(HERE/"post_live.cpp")).encode())
    return files
def parse(raw):
    lines={}
    for line in raw.splitlines():
        key,*f=line.split()
        lines.setdefault(key,[]).append(list(map(int,f)))
    need(raw.endswith("PASS\n"),"incomplete")
    need([z[-2:] for z in lines["before"]]==[[2,0],[3,1],[4,1],[4,1]],"first turn")
    need([z[2] for z in lines["piece"]]==list(CARD),"wrong private stream")
    need(all(set(z[-2:])=={42,113} for z in lines["piece"]),"inactive helper")
    need(lines["review"]==[[65308248,32396,32396,59405756]],"schedule")
    need(len(lines["match"])==1 and lines["match"][0][1:]==[1,1,1,0],"match")
    need(lines["result"]==[[0,1,1,2,0x21402,0x1401],[1,1,1,0,0x21402,0x1401],
                            [2,0,0,0,0x1401,0x1401]],"review")
    need(len(lines["decision"])==36 and all(z[-5:]==[0,0,0,0,0x1401] for z in lines["decision"]),"denied")
    return lines
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="mail-desk-") as td:
        d=Path(td);files=sources(d)
        cmd=["verilator_bin","--cc","--savable","-Wno-WIDTH","-Wno-fatal","--top-module","bank_joint",
              "--exe","compare.cpp","-CFLAGS","-O2 -std=c++17",*files]
        log=execute(d,*cmd);need(not any(x in log for x in ("UNOPTFLAT","MULTIDRIVEN","LATCH")),log[-650:])
        execute(d,"make","-j1","-C","obj_dir","-f","Vbank_joint.mk","OPT_FAST=-O2","Vbank_joint",timeout=120)
        with (out/"pins.txt").open("x") as f:
            status=sp.run([d/"obj_dir/Vbank_joint"],stdout=f,stderr=sp.STDOUT,cwd=d,timeout=172)
        raw=text(out/"pins.txt");need(not status.returncode,raw[-730:])
        lines=parse(raw)
        save(out/"result.json",dict(inputs=pins(d,files+["compare.cpp"]),command=cmd,record=lines))
        print(lines["match"],lines["review"],lines["result"])
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
