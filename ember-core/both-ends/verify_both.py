"""Check the recorded runs and optionally recompile each digital comparison."""
from pathlib import Path
import argparse,json,subprocess,sys,tempfile
import page
HERE=Path(__file__).resolve().parent

def run(*args):
    subprocess.run([sys.executable,"-B",*args],cwd=HERE,check=True)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rtl",action="store_true",help="rebuild all 13 compiled checks")
    args=cli.parse_args()
    if page.page()!=(HERE/"Both-Ends.html").read_text(encoding="utf8"):raise ValueError("viewer")
    data=json.loads((HERE/"replays.json").read_bytes())
    print("PASS schedules, reports, response times and viewer",flush=True)
    if not args.rtl:return
    with tempfile.TemporaryDirectory(prefix="both-ends-check-") as tmp:
        tmp=Path(tmp)
        def fixture(lab,k):
            path=tmp/f"{lab}-{k}.json"
            path.write_text(json.dumps(json.loads((HERE.parent/lab/"results.json").read_bytes())[k]))
            return path
        def test(name,*args):
            out=tmp/(name+".json")
            run(*args,out)
            if json.loads(out.read_bytes())!=data[name]:raise ValueError("different "+name)
            print("PASS fresh",name,flush=True)
            return out
        def pocket(k):return fixture("pocket-guide",k)
        depth=test("measure","measure.py",pocket("choices"),fixture("sixteen-doors","full"))
        test("scalar","scalar.py")
        test("structure","drive.py","structure","fast","7,8")
        samples=[pocket(k) for k in ("timing","triples","boundary")]
        for job,version,slots in [("bench","fast","8"),("unchanged","original","8"),("lower","fast","2,4"),
                                  ("walk","walk","7"),("seven","fast","7")]:
            test(job,"drive.py","bench",version,slots,*samples)
        test("pulse","pulse.py",depth)
        test("control","drive.py","control","fast","2,8",samples[1])
        test("deepest","drive.py","witness","fast","8,7",depth,"0")
        test("cut","drive.py","witness","fast","8,7",depth,"1")
        test("damage","drive.py","damage","fast","8,7",pocket("order"))

if __name__=="__main__":main()
