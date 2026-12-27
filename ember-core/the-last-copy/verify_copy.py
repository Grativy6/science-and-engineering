"""Check stored results or rebuild the complete public circuit studies."""
import argparse,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent

def need(x,why):
    if not x:raise ArithmeticError(why)

def verify(data):
    f=data["faults"]
    need(data["laps"]["counts"]==[1966081,131070,2,3,15990932],"lap totals")
    need(f["counts"]==[4096,4032,6016,4224,1792,930,84],"cuts")
    need(f["twins"]==[[0,0,1,1],[1,1,0,1]],"histories")
    need(len(f["rows"])==4*21,"cases")
    for i,row in enumerate(f["rows"]):
        mode,k=divmod(i,21)
        need(row[:2]==[mode,k],"order")
        need(row[6]==65535*int(mode!=0 or k<14),"generation")
        need(row[-1]==int(k>=[21,8,7,14][mode]),"hold")
    need([x["top"] for x in data["proof"]]==["reuse_proof","reuse_proof","sweep_proof"],"solver")
    need("Induction step proven: SUCCESS!" in data["proof"][0]["verdict"],"induction")

    need("model found: FAIL!" in data["proof"][1]["verdict"][-1],"missing positive witness")
    need("no model found: SUCCESS!" in data["proof"][2]["verdict"][-1],"sequence")
    need(data["laps"]["wraps"]==[[1,983040,7995447],[2,1966080,15990890]],"wrap clocks")
    for j,row in enumerate(f["rows"][:21]):
        need(row[3]==64-(1<<min(6,j//2)),"slot clear order")
        need(row[4]==((1<<min(6,max(0,j-1)//2))-1 if j<16 else 0),"readback order")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--clock",action="store_true",help="Rebuild all trials with Verilator, Icarus and Yosys")
    args=p.parse_args()
    d=json.loads((HERE/"signals.json").read_bytes())
    verify(d)
    html=(HERE/"The-Last-Copy.html").read_text(encoding="utf8")
    need(json.loads(re.search("const exp=(.+?);",html).group(1))==d,"viewer inputs")
    print("PASS published runs, controls and viewer")
    if args.clock:
        from record import generate
        fresh=generate()
        verify(fresh)
        need(fresh==d,"the new run differs from the published evidence")
        print("PASS all recorded outcomes reproduced")
