"""Map the logical timer and complete writer. Certify the eight-state lower bound."""
from post_root import HERE,ROOT,assemble,CONFIG,execute,need,sha,save,pins,change
from post_cases import experiments,vectors,bench,text,OUTPUTS
from post_run import digest
from stamp_price import reach
from writer_price import fanout
from echo_build import prepare
from collections import Counter
from pathlib import Path
import itertools,json,tempfile,sys,re
def step(q,letter):
    # 0 cold, 1 released, then three pending phases per recipient.
    # a/b are owner presses. l/h are low/high with the key released.
    # A/B make a single terminal launch for that recipient.
    if letter in "AB":return 0,q==(4 if letter=="A" else 7)
    if q<2:return (1 if letter in "lh" else (2 if letter=="a" else 5) if q==1 else 0),False
    i=(q-2)%3
    if letter in "ab":return (q if i==0 else 0),False
    return q+int((i==0 and letter=="l") or (i==1 and letter=="h")),False
def words(last,limit):
    for n in range(limit+1):
        for pref in itertools.product("lhab",repeat=n):
            for suffix in last:yield "".join(pref)+suffix
def run(q,w):
    accept=False
    for c in w:q,accept=step(q,c)
    return q,accept
def lower():
    paths={};separates={}
    for w in words([""],4):
        q,a=run(0,w)
        paths.setdefault(str(q),w)
    need(len(paths)==8,"unreachable state")
    for x,y in itertools.combinations(range(8),2):
        suffix=next(w for w in words("AB",3) if run(x,w)[1]!=run(y,w)[1])
        separates[f"{x}/{y}"]=suffix
    # Three bits would fill all eight binary words. Every fixed, independent
    # asynchronous hold/force of those bits has a power-of-two image size.
    ranks=Counter()
    for op in itertools.product(range(3),repeat=3):
        outputs={tuple(bit if bit<2 else (x>>i)&1 for i,bit in enumerate(op)) for x in range(8)}
        ranks[str(len(outputs))]+=1
    withdraw_a=[0,1,0,0,0,5,6,7];withdraw_b=[0,1,2,3,4,0,0,0]
    need(len(set(withdraw_a))==len(set(withdraw_b))==5 and "5" not in ranks,ranks)
    return dict(paths=paths,pairs=separates,images=dict(ranks),withdraw_a=withdraw_a,withdraw_b=withdraw_b)
def normalization(log):
    return "\n".join(line for line in log.splitlines() if line.startswith(("pin ","end ","PASS ")))
def clear_probes(log):
    mask=0
    for name,width in OUTPUTS:
        mask=(mask<<width)+(0 if name in ("ticket","situation","middle") else (1<<width)-1)
    lines=[]
    for line in log.splitlines():
        if line.startswith("pin "):
            start,bits=line.rsplit(" ",1)
            line=start+" "+format(int(bits,16)&mask,f"0{len(bits)}x")
        lines.append(line)
    return "\n".join(lines)
def price(d,out,files,label,block,reverse,source):
    style,mode=CONFIG[label]
    commands=" ".join(files[::-1] if reverse else files)
    ys=f"""read_verilog -sv {commands}
chparam -set STYLE {style} -set MODE {mode} {block}
synth -top {block} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe ./usr/bin/berkeley-abc -liberty cells.lib
read_liberty -lib cells.lib
clean; check -assert; stat -liberty cells.lib
write_json mapped.json
write_verilog -noattr gates.v"""
    response=execute(d,"yosys","-Q","-T","-p",ys)
    net=json.loads((d/"mapped.json").read_bytes())["modules"][block]
    counts=Counter(c["type"] for c in net["cells"].values())
    need(not any(x.startswith("$") for x in counts),"unmapped")
    regs=sum(n for x,n in counts.items() if x.startswith("DFF"))
    area=float(re.search(r"Chip area for module [^:]+: ([\d.]+)",response)[1])
    guard=reach(net)
    summary=dict(name=label,top=block,reversed=reverse,ff=regs,cells=sum(counts.values()),area=area)
    print(summary,flush=True)
    r=dict(**summary,script=ys,gate=sha(d/"gates.v"),controls=guard)
    if block=="post_timer":
        need(regs==[4,5,3][style],label)
    if block in ("post_writer","post_core"):
        table=fanout(net,("helper","draft_a","draft_b","report","reported_notice","splice","helper_piece",
                    "suggestion","back","arm_key","notice","deny","token_id","button"))
        for n in ("draft_a","draft_b","helper"):need(table[n]==["draft"],n)
        for n in ("report","reported_notice","splice","helper_piece","suggestion","back"):need(not table[n],n)
        for n in ("arm_key","notice","deny","token_id","button"):need("effects" in table[n],n)
        stop=guard["resets"]
        need("deny" in stop and not set(stop).intersection({"source","arm_key","target","notice","button","token_id","token_valid","journal","report","reported_notice","turn","set_map","trap","halted"}),stop)
        r["fanout"]=table
        if (block=="post_writer" and (not reverse or not style)) or (block=="post_core" and not style):
            source_code=change(bench(),"post_writer #(.STYLE(STYLE),.MODE(MODE)) device(.*);",block+" device(.*);")
            if block=="post_core":
                source_code=change(source_code,"    reg [1:0] old;","    assign situation=0;assign ticket=0;\n    reg [1:0] old;")
            (d/"gates_tb.sv").write_text(source_code)
            execute(d,"iverilog","-g2012","-s","post_test",f"-Ppost_test.STYLE={style}","-o","sim","gates_tb.sv","gates.v","models.v")
            result=normalization(execute(d,"vvp","sim",timeout=83))
            ref=normalization(text(source/(label+".txt")))
            if block=="post_core":ref=clear_probes(ref)
            if result!=ref:
                diff=[f"{j} {x}\n  {y}" for j,(x,y) in enumerate(zip(ref.splitlines(),result.splitlines())) if x!=y]
                (out/(label+"-diff.txt")).write_text("\n".join(diff[:18]))
                need(False,(label,len(diff)))
            r["transcript"]=digest(result)
            print("PASS mapped trace",block,label,reverse,flush=True)
    return r
def wrappers(d):
    top=text(HERE/"post.sv").split(");",1)[0]+");"
    top=change(top,"module post_permission #","module post_timer #")
    top=change(top,"ticket,output wire [2:0] situation","ticket")
    top+="\n    post_permission #(.STYLE(STYLE),.MODE(MODE)) u(.situation(),.*);\nendmodule\n"
    # Count an integrated version with the same interface as One Borrowed
    # Piece plus new local inputs, with timer probes removed.
    prod=text(d/"post_writer.sv")
    prod=change(prod,"module post_writer #","module post_core #")
    prod=change(prod,"input wire reported_notice,output wire [1:0] ticket,output wire [2:0] situation,","input wire reported_notice,")
    prod=change(prod,"localparam integer CONTROL=0;","wire [1:0] ticket;wire [2:0] situation;\n    localparam integer CONTROL=0;")
    (d/"measured.sv").write_text(top+prod)
def main(out,source):
    bound=lower()
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="post-price-") as wd:
        d=Path(wd);prepare(d,[]);files=assemble(d)+["measured.sv"]
        wrappers(d)
        execute(d,"yosys","-Q","-T","-p","read_liberty -ignore_miss_func -ignore_miss_data_latch cells.lib; write_verilog -noattr models.v")
        (d/"drive.txt").write_text(vectors(experiments()))
        rows=[]
        for rev in (False,True):
            for label in ("shared","reference","sampled"):
                for block in ("post_timer","post_core","post_writer"):
                    rows.append(price(d,out,files,label,block,rev,source))
        save(out/"size.json",dict(inputs=pins(d,files),library=sha(d/"cells.lib"),abc=sha(d/"usr/bin/berkeley-abc"),
            bound=bound,rows=rows))
if __name__=="__main__":main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve() if len(sys.argv)>2 else ROOT/"turns")
