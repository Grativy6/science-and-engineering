"""Check the race and optionally rebuild the complete paired trace comparison."""
from pathlib import Path
import sys,tempfile,subprocess,json,argparse
import page
HERE=Path(__file__).resolve().parent
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rtl",action="store_true",help="Recompile all four paired controllers.")
    args=cli.parse_args()
    if page.page()!=(HERE/"Photo-Finish.html").read_text(encoding="utf8"):
        raise ValueError("different viewer")
    print("PASS all timing pairs, benchmarks, brackets, shared deadlines and viewer",flush=True)
    if not args.rtl:return
    with tempfile.TemporaryDirectory(prefix="photo-finish-") as t:
        root=Path(t)
        tests=json.loads((HERE.parent/"pocket-guide/results.json").read_bytes())["triples"]
        inputs=root/"triples.json";inputs.write_text(json.dumps(tests))
        out=root/"results.json"
        subprocess.run([sys.executable,"-B","paired.py",inputs,out],check=True,cwd=HERE)
        if json.loads(out.read_bytes())!=json.loads((HERE/"paired.json").read_bytes()):
            raise ValueError("different compiled controls")
        print("PASS fresh two-edge versus four-phase replay")
if __name__=="__main__":main()
