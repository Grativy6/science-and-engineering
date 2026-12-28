"""Build the actual circuit and reuse the independent Quarter Turn stimuli."""
import sys,json,tempfile,runpy
from pathlib import Path
import ends
from ends import read,need,change,old,sources,schedule,QUARTER
Q=ends.quarter
ROOT=Path(__file__).resolve().parent
TESTS={"bench","witness","damage","control","structure"}
FIRE="""// Four external clocks. At most one changes at each eighth-turn.
// With seven work slots we still issue the final, veto-only falling edge.
void fire(int e){
#if EVENTS >= 7
    switch(e){
    case 0:d.clk=1;break;
    case 1:d.eighth=1;break;
    case 2:d.quad=1;break;
    case 3:d.third=1;break;
    case 4:d.clk=0;break;
    case 5:d.eighth=0;break;
    case 6:d.quad=0;break;
    case 7:d.third=0;break;
    }
    d.eval();
#if EVENTS == 7
    if(e==6){d.third=0;d.eval();}
#endif
#elif EVENTS == 4
    if(e==0)d.clk=1;
    else if(e==1)d.quad=1;
    else if(e==2)d.clk=0;
    else d.quad=0;
    d.eval();
#else
    d.clk=e==0;d.eval();
#endif
}"""

def cpp(test,variant):
    s=read(QUARTER/(test+".cpp"))
    s=s[:s.index("// Q lags")]+FIRE+s[s.index("\n}",s.index("void fire("))+2:]
    if test=="bench" and variant=="fast":
        s=s.replace("nd<17","nd<16").replace("nd==17","nd==16")
    if test=="control":
        s=s.replace("rate==4","rate==8").replace("#if EVENTS==4","#if EVENTS>=4")
        s=s.replace("    d.quad=0;\n#endif","    d.quad=0;\n#if EVENTS==8\n    d.eighth=d.third=0;\n#endif\n#endif")
    if test=="witness":
        s=change(s,"need(p.id==cursor,\"wrong leaf\");","""need(cursor<=p.id && p.id<end,"wrong leaf");
            int slot=(p.id-cursor)/stride,base=(p.id-cursor)%stride;""")
        s=s.replace("0,0,cursor)","slot,base,p.id)")
        s=s.replace("1852:1833","1679:1649")
    return s

def harness(test):
    s=read(QUARTER/(test+".py"))
    if test=="witness":
        s=s.replace("==(2 if bits==32 else 1)","==1")
    if test=="structure":
        s=s.replace('more={"quad"} if rate==4 else set()', 'more=set(["eighth","quad","third"]) if rate>=7 else ({"quad"} if rate==4 else set())')
        s=s.replace('if rate==4:by_edge["quad"]=[0,0]','for k in sorted(more):by_edge[k]=[0,0]')
        s=s.replace('need(all(n for v in by_edge.values() for n in v),"no unused phase")',
                    '''need(all(n>0 for v in by_edge.values() for n in v),"edge use")
    if rate==7:need(by_edge["third"][0]==1,"only veto on last fall")''')
    return s

def main():
    test,variant,slots=sys.argv[1:4]
    need(test in TESTS and variant in ("original","walk","fast"),"unknown job")
    del sys.argv[1:4]
    rates=[int(q) for q in slots.split(",")]
    need(all(r in (2,4,7,8) for r in rates),"rates")
    if test=="control":need(rates==[2,8],"paired")
    base_sources=sources
    export=Q.sources
    with tempfile.TemporaryDirectory(prefix="both-ends-") as td:
        temp=Path(td)
        if test!="structure":(temp/(test+".cpp")).write_text(cpp(test,variant))
        def supply(bits,folder,rate,joint=True,cut=0):
            Q.sources=export
            try:return base_sources(bits,folder,rate,variant,cut)
            finally:Q.sources=supply
        def run(fn):
            results=[fn(temp/f"{b}-{r}",b,r) for b in (32,33) for r in rates]
            need(len(sys.argv)==2,"result")
            with Path(sys.argv[1]).open("x") as f:json.dump(results,f,indent=1)
        Q.sources=supply
        Q.run_all=run
        Q.HERE=temp
        Q.timebook=lambda b,r,joint=True,cut=0:schedule(b,r,variant,cut)
        if test=="witness":Q.PEAK=ends.LIMIT
        code=harness(test)
        exec(compile(code,str(QUARTER/(test+".py")),"exec"),{"__name__":"__main__"})
if __name__=="__main__":main()
