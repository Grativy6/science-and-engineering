"""Two clocking choices for the same scalar reader, with the same ROM."""
from pathlib import Path
import sys,json,tempfile
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"pocket-guide"
sys.path.insert(0,str(BASE))
import guide,ddr
from guide import old,read,change,need,lane,REPLAY,words,layout,EDGES

# Time counted from the first rising edge. A result crossing the boundary
# is sampled at the next rising edge. The consumer sees a registered status.
def times(bits,dual):
    pocket={32:2035,33:1946}[bits]
    raw=pocket-1-16
    bridge=((raw+1)//2 if dual else raw)+1
    return dict(raw=raw,capture=bridge,ready=bridge+1,reply=bridge+10)


def resolve(s):
    a=s.index("    wire [9:0] shifted")
    b=s.index("    // One unit",a)
    s=s[:a]+read(HERE/"divide.inc")+"\n\n"+s[b:]
    return change(s,"""                  count<=count+1'b1;
                  if(count<=32)begin
                      quot<={quot[31:0],accept};""","""                  count<=count+(count>0 && count<33 ? 6'd2 : 6'd1);
                  if(count<33)begin
                      quot<=leading ? {quot[31:0],digit[0]} : {quot[30:0],digit};""").replace(
        "if(count==32 && BITS==32)","if(count==31 && BITS==32)")


def top(s,dual):
    s=change(s,"    wire awake=reset_n && decoded;", """    // Only stable rising-edge status can wake the original permission
    // circuit. The private result is held across this handoff.
    reg accepted,refused,started;
    reg [BITS-1:0] entry_word;
    wire changed=!binding || stop || key!=entry_word;
    reg late;
    always @(negedge clk or negedge reset_n)
        if(!reset_n)late<=0;
        else if(started && !accepted && !refused && changed)late<=1;
    always @(posedge clk or negedge reset_n)begin
        if(!reset_n)begin
            started<=0;accepted<=0;refused<=0;entry_word<=0;
        end else begin
            if(!started)begin started<=1;entry_word<=key;end
            if(!accepted && !refused && (candidate || fault))begin
                if(candidate && !fault && !late && !changed)accepted<=1;
                else refused<=1;
            end
        end
    end
    assign decoded=accepted;
    assign failed=refused;
    wire awake=reset_n && accepted;""")
    if not dual:
        part=s[s.index("    reg late;"):s.index("    always @(posedge clk or negedge reset_n)begin")]
        s=change(s,part,"    wire late=1'b0;\n")
    s=change(s,"    wire start=stage==0;", "    wire candidate,fault;\n    wire start=stage==0;")
    return change(s,".valid(decoded),.failed(failed)",".valid(candidate),.failed(fault)")


def sources(bits,folder,dual):
    files=guide.sources(bits,folder)
    for name in ("prefix.sv","windows.sv","skip.sv","resolve.sv","top.sv"):
        p=folder/name
        s=read(p)
        if name=="resolve.sv":s=resolve(s)
        if name=="top.sv":s=top(s,dual)
        elif dual:s=ddr.translate(name,s,bits)
        p.write_text(s,encoding="utf8")
    return files


def build(tmp,bits,dual,cpp,modify=None):
    tmp.mkdir(exist_ok=True)
    src=tmp/"src"
    files=sources(bits,src,dual)
    if modify:modify(src)
    return old.build(tmp,bits,"first_light",list(map(str,files+[cpp])))


def four(fn):
    with tempfile.TemporaryDirectory(prefix="edge-check-") as t:
        results=[fn(Path(t)/f"{bits}-{int(dual)}",bits,dual) for bits in (32,33) for dual in (False,True)]
    if len(sys.argv)==2:
        with Path(sys.argv[1]).open('x',encoding='utf8') as f:json.dump(results,f,indent=1)


if __name__=="__main__":
    if len(sys.argv)!=4 or sys.argv[2] not in ("single","dual") or sys.argv[1] not in ("32","33"):
        raise SystemExit("Use 32 or 33, single or dual, and a fresh directory")
    for f in sources(int(sys.argv[1]),Path(sys.argv[3]),sys.argv[2]=="dual"):print(f.name)
