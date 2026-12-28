"""The same G1 controller specialized for four serial set attempts per route."""
from pathlib import Path
from ink_root import HERE,ROOT as PREVIOUS,SHIFT,assemble as parent,text,change,need,execute,prepare,pins,sha,save
import sys,tempfile,json,hashlib
ROOT=SHIFT/"seven-01"
def cell_order(destination,common_first=False):
    private=[1,2,3] if destination==1 else [4,5,6]
    return ([0]+private) if common_first else (private+[0])
def words(destination,common_first=False):
    path=[0]
    for i in cell_order(destination,common_first):path.append(path[-1]|(1<<i))
    return path
def variant(shared_first=False):
    # Replace constants and the unrolled prefix/mask only. The handshake,
    # clocking, addresses, late veto and reservation logic are unchanged.
    s=text(HERE/"ink_store.sv")
    s=change(s,"parameter integer W=5,FAULT=0","parameter integer W=7,FAULT=0")
    s=change(s,"localparam [1:0] LAST=W==2 ? 0:W==3 ? 1:2;","localparam [1:0] LAST=3;")
    s=s[:s.index("    wire [W-1:0] full=")]+"""    wire [W-1:0] full=destination ? 7'h71:7'h0f;
"""+s[s.index("    wire observed="):]
    fmt=lambda n:f"7'd{n}"
    def table(values):return "".join(f"index=={j} ? {fmt(values[j])} : " for j in range(3))+fmt(values[3])
    def value(key,who):
        path=words(who,shared_first)
        return table(path[:-1] if key=="prefix" else [a^b for a,b in zip(path,path[1:])])
    rows=""
    for key in ("prefix","mask"):
        rows+=f"    wire [W-1:0] {key}=destination ? ({value(key,2)}) : ({value(key,1)});\n"
    s=s[:s.index("    wire [W-1:0] first=")]+rows+s[s.index("    wire [W-1:0] next="):]
    start=s.index("    wire [W-1:0] first_fast=")
    return s[:start]+f"    wire [W-1:0] first_fast=update==B ? {fmt(words(2,shared_first)[1])} : {fmt(words(1,shared_first)[1])};\n"+s[s.index("    assign program_bit="):]
def assemble(d,control=False):
    files=parent(d);files.remove("ink_store.sv")
    (d/"seven_storage.sv").write_text(variant(control),encoding="utf8",newline="\n")
    (d/"seven_read.sv").write_bytes((HERE/"seven_read.sv").read_bytes())
    return files+["seven_storage.sv","seven_read.sv"]
def who(q):
    a=(q&14).bit_count();b=(q&112).bit_count();c=q&1
    return 1 if a>b and a+c>=2 else 2 if b>a and b+c>=2 else 0
def one(q,n):return {q}|{q^(1<<j) for j in range(n)}
def possible(q,n):
    # A lost set of any one bit can be hidden on every controller read.
    # The owner can then see a different one-bit readout error.
    physical={q}|{q&~(1<<j) for j in range(n) if q>>j&1}
    return set().union(*(one(v,n) for v in physical))
def bound():
    matrix=[]
    for n in range(1,8):
        empty=one(0,n)
        pool={word:possible(word,n) for word in range(1,1<<n)}
        qualified=[word for word,obs in pool.items() if not obs.intersection(empty)]
        count=sum(not pool[a].intersection(pool[b]) for a in qualified for b in qualified if a!=b)
        need(all(word.bit_count()>=4 for word in qualified) and bool(count)==(n==7),n)
        matrix.append(dict(n=n,targets=len(pool),clear_of_empty=len(qualified),pairs=count))
    clean={r:[] for r in (1,2)};after={r:set() for r in (1,2)}
    for r in (1,2):
        word=words(r)[-1]
        # Include a retained mark from the other side or one unwanted
        # already set cell. The gate can release only on an exact read.
        for physical in sorted(one(word,7)):
            obs=sorted(one(physical,7))
            need(all(who(q)==r for q in obs),(r,physical))
            need(min(x.bit_count() for x in obs)>=2,"reopen")
            clean[r].append([physical,obs]);after[r].update(obs)
        # No positive attribution when this recipient has never approved.
        # A common mark requires prior successful progress on some side.
        for bank in range(128):
            own=(bank&(14 if r==1 else 112)).bit_count()
            other=(bank&(112 if r==1 else 14)).bit_count()
            if own or ((bank&1) and other<2):continue
            need(all(who(q)!=r for q in one(bank,7)),("false attribution",r,bank))
    need(not after[1].intersection(after[2]),"overlap")
    return dict(widths=matrix,recovery={str(k):v for k,v in clean.items()},
        decisions="".join("?AB"[who(q)] for q in range(128)))
if __name__=="__main__":
    x=bound();print(x["widths"])
    if sys.argv[1:]==["--save"]:save(ROOT/"lower.json",x)
    need(json.loads((ROOT/"lower.json").read_bytes())==x,"bound")
    print("PASS 128 observations, 16 possible banks behind an exact final observation")
