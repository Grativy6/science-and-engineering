"""Behavioral lower bounds with equal-length prefixes at the fixed gate boundary."""
from scope_build import SOURCES
from echo_build import HERE,SHIFT,execute,sha,save,need
from pathlib import Path
import tempfile,sys,shutil,itertools

def run(out):
    out.mkdir()
    orig=(HERE/"scope_test.sv").read_text()
    need(orig.count("    initial begin")==1 and orig.count("finish=0;repeat(4)tick();")==1,"fixture shape")
    base=orig.split("    initial begin")[0].replace("finish=0;repeat(4)tick();","finish=0;repeat(3)tick();")
    program=base+(HERE/"scope_suffix.svh").read_text()
    results=[]
    with tempfile.TemporaryDirectory(prefix="scope-bound-") as tmp:
        d=Path(tmp)
        for f in SOURCES:shutil.copyfile(f,d/f.name)
        (d/"size.sv").write_text(program)
        # Projection changes only the policy sweep. The ten prefix rows run
        # with the all-yes relation, so the two implementations must agree.
        for fault in (0,1):
            execute(d,"iverilog","-g2012","-s","scope_test",f"-Pscope_test.FAULT={fault}",
                    "-o","size",*[f.name for f in SOURCES],"size.sv")
            log=execute(d,"vvp","size")
            (out/f"matrix-{fault}.txt").write_text(log)
            need("PASS" in log,"matrix failed")
            table=[[None]*9 for _ in range(10)]
            policy=[[None]*4 for _ in range(16)]
            for line in log.splitlines():
                tokens=line.split()
                if not tokens:continue
                if tokens[0]=="suffix":
                    x,y,v=map(int,tokens[1:])
                    need(table[x][y] is None,(x,y))
                    table[x][y]=v
                if tokens[0]=="policy":
                    p,i,w,v=map(int,tokens[1:])
                    want=(p>>(i&1)&5)!=0 and (p>>(i&2)&3)!=0 if fault else p&(1<<i)
                    need(bool(want)==bool(w) and v==w<<i,(fault,p,i,v))
                    policy[p][i]=v
            need(all(v is not None for t in (table,policy) for r in t for v in r),"missing row")
            need(len({tuple(r) for r in table})==10,"state alias")
            results.append((table,policy))
        need(results[0][0]==results[1][0],"unexpected projection effect")
        sizes=[len({tuple(r) for r in p}) for t,p in results]
        exact,unsafe=results[0][1],results[1][1]
        collisions=[(p,k) for p in range(16) for k in range(4) if unsafe[p][k] and not exact[p][k]]
        omissions=[(p,k) for p in range(16) for k in range(4) if exact[p][k] and not unsafe[p][k]]
        need(sizes==[16,10] and len(collisions)==8 and not omissions,"mask counts")
        word=results[0][0]
        # Separate the information in the route observation from yes/no.
        signatures=[[bool(v) for v in r] for r in word]
        need(len({tuple(r) for r in signatures})==10,"booleans")
        distinguishing={f"{i}-{j}":next(k for k in range(9) if signatures[i][k]!=signatures[j][k])
                        for i,j in itertools.combinations(range(10),2)}
        data=dict(writer=word,first_difference=distinguishing,exact=exact,split=unsafe,signatures=sizes,
                  false_positive=collisions,false_negative=omissions,fixture_sha=sha(d/"size.sv"))
        save(out/"results.json",data)
        print("PASS 90 prefix/suffix trials per build, 45 distinguished pairs, 16 exact policy signatures vs 10 projected")
        print("Crossed grants",collisions)
if __name__=="__main__":run(Path(sys.argv[1]).resolve())
