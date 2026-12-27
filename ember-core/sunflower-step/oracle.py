"""Re-run Skip Ahead's uncapped original Cartesian product against the new stage."""
from sun import BASE,HERE, Path, old, sys, json, need, sources, tempfile
SKIP=HERE.parent/"skip-ahead"


def test(tmp):
    original=(SKIP/"enumerate.cpp").read_text(encoding="utf8")
    # Keep the independent physical recipe and the complete, unpruned loops.
    a=original.index("struct Probe{")
    b=original.index("    void observe(",a)
    c=original.index("        int hits=0;",b)
    e=original.index("struct Group{",c)
    probe="""
struct Probe{
    Vleaf_probe d;
    int ticks=0,phases=0,weighted=0;
    void advance(){
        phases+=d.checking;
        d.index=0;d.clk=1;d.eval();d.clk=0;d.eval();
        need(++ticks<1000000,"unterminated");
    }
    void move(){
        weighted+=d.span;
        if(d.index+1==d.count){
            need(weighted==int(d.weight),"bad group sum");
            weighted=0;advance();
        }else{d.index++;d.eval();}
    }
    void next(){
        while(!d.finished && !d.kept){if(d.emit)move();else advance();}
    }
    void begin(){
        d.reset_n=d.run=d.clk=d.index=0;d.eval();advance();ticks=phases=0;
        d.reset_n=d.run=1;d.eval();next();
    }
"""
    observe=old.patch(original[b:c],"need(d.testing &&","if(!answer)return;\n        need(d.kept &&")
    observe=old.patch(observe,'need(bool(d.quick)==one,"fast-path qualification");',
        'if(one)need(d.quick,"missing early certificate"); if(d.quick)for(int i=1;i<=7;i++)if(used_port(mask,i))need(hi[i]<2*i,"bad range certificate");'.replace("used_port(mask,i)","(mask & (1<<(i-1)))"))
    src=original[:a].replace("Vprobe.h","Vleaf_probe.h")+probe+observe+"        move();next();\n    }\n};\n"+original[e:]
    src=old.patch(src,"hardware.phases==phases","hardware.phases==14701 && phases==54642")
    src=old.patch(src,"<<hardware.ticks",r'<<hardware.ticks<<",\"visited\":"<<hardware.phases')
    staged=tmp/"source"
    files=[f for f in sources('four',staged,False) if f.name in ("format.svh","skip.sv","phase.sv")]
    (staged/"all.cpp").write_text(src,encoding="utf8")
    exe=old.build(tmp,33,"leaf_probe",list(map(str,files+[BASE/"leaf_probe.sv",staged/"all.cpp"])))
    r=json.loads(old.run(tmp,exe))
    need(r["ticks"]==17676 and r["totals"]["emitted"]==256160,"aggregate")
    print("PASS",r["phases"],r["visited"],r["ticks"],r["totals"])
    return r


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="step-oracle-") as tmp:
        data=test(Path(tmp))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(data,f,indent=1)
