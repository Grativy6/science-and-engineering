"""Review retained evidence and optionally recompile the selected reader tests."""
from pathlib import Path
import argparse,subprocess,sys,tempfile,json
import page
HERE=Path(__file__).resolve().parent

def check():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rtl",action="store_true",help="also rebuild the two final arithmetic alternatives")
    args=parser.parse_args()
    if page.page()!=(HERE/"Short-Circuit.html").read_text(encoding="utf8"):raise ValueError("viewer")
    expected=json.loads((HERE/"replays.json").read_bytes())
    def run(*cmd):
        subprocess.run([sys.executable,"-B",*cmd],cwd=HERE,check=True)
    with tempfile.TemporaryDirectory(prefix="short-check-") as tmp:
        tmp=Path(tmp)
        for bits in (32,33):run("export_pair.py",str(bits),tmp/str(bits))
        print("PASS timing comparison, offline viewer and both reader exports",flush=True)
        if not args.rtl:return
        def fixture(lab,name):
            out=tmp/(lab+"-"+name+".json")
            source=json.loads((HERE.parent/lab/"results.json").read_bytes())
            out.write_text(json.dumps(source[name]),encoding="utf8")
            return out
        def pocket(name):return fixture("pocket-guide",name)
        def test(key,*cmd):
            dest=tmp/(key+".json")
            run(*cmd,dest)
            if json.loads(dest.read_bytes())!=expected[key]:raise ValueError("mismatch "+key)
            print("PASS",key,flush=True)
        test("bounds","bounds.py")
        test("ranks","ranks.py")
        profile=fixture("quarter-turn","profile")
        samples=[pocket(k) for k in ("timing","triples","boundary")]
        checks={"order":[pocket("choices"),fixture("sixteen-doors","full"),profile],
                "bench":samples,"control":[samples[1]],"damage":[pocket("order")],
                "witness":[profile,"0"],"cut":[profile,"1"]}
        for version,script in (("scaled","final_replay.py"),("ranked","ranked.py")):
            for name,inputs in checks.items():
                test(version+"_"+name,script,version,"witness" if name=="cut" else name,*inputs)

if __name__=="__main__":check()
