"""Clocked bench, independent admission check, connectivity and optional gate estimates."""
from pathlib import Path
import os,subprocess as sp,json,hashlib,shutil,tempfile,sys,re
from collections import Counter
HOME=Path(__file__).resolve().parent
RULE=HOME.parent/"save-my-seat/seat_reader.sv"
RECEIPT=HOME.parents[1]/"ember-core/why-it-closed/receipt.sv"
def need(x,msg):
    if not x:raise ValueError(msg)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pins(net):
    mod=json.loads(net.read_bytes())['modules']['last_pulse']
    ports=mod["ports"]
    src={bit:key for key,info in ports.items() if info['direction']=='input' for bit in info['bits']}
    producers={}
    for instance,cell in mod['cells'].items():
        conn=cell['connections'];directions=cell['port_directions']
        inputs={b for key,bits in conn.items() if directions[key]=="input" for b in bits}
        for key,bits in conn.items():
            if directions[key]=="output":
                for bit in bits:
                    need(bit not in producers,instance)
                    producers[bit]=(instance,inputs)
    def trace(out):
        found=set();visited=set();pending=list(ports[out]['bits']);inside=set()
        while pending:
            b=pending.pop()
            if not isinstance(b,int) or b in visited:continue
            visited.add(b)
            if b in src:found.add(src[b]);continue
            name,inputs=producers[b]
            inside.add(name)
            pending.extend(inputs)
        return sorted(found),inside
    protected="ready wr wdata blink event_out".split()
    detail={k:trace(k) for k in protected+["done","mosi","cs_n","sck"]}
    for name in protected:need("hold_ok" not in detail[name][0],name)
    need("hold_ok" in detail["done"][0],"disconnected positive control")
    need(set("main_ok clk enrolled approved_load verified_local live_load approve owner_live changed durable tag word_q".split())<=set(detail["blink"][0]),"guard lost")
    return {key:v[0] for key,v in detail.items()}

def run(out,lib=None):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="last-pulse-") as wd:
        d=Path(wd)
        files=[RULE,RECEIPT]+[HOME/f for f in ("pin_gate.sv","witness_spi.sv","last_pulse.sv","bench.sv","identity_check.sv")]
        for p in files:shutil.copyfile(p,d/p.name)
        def call(*cmd):
            r=sp.run(cmd,cwd=d,text=True,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=120)
            need(not r.returncode,r.stdout[-1300:]);return r.stdout
        def yosys(cmd):return call("yosys","-Q","-T","-p",cmd)
        call("iverilog","-g2012","-s","test","-o","sim",*[f.name for f in files[:-1]])
        sim=call("vvp","sim")
        need("paired_checks" in sim,sim[-250:])
        (out/"pins.txt").write_text(sim)
        proof="""read_verilog -sv seat_reader.sv pin_gate.sv identity_check.sv
prep -top identity_check -flatten
async2sync; opt; check -assert
sat -seq 6 -set-init-zero -set main_ok 1 -set-at 1 main_ok 0 -set approve 0 -set-at 3 approve 1 -set-at 3 word_q 5121 -prove-skip 5 -prove bad 0 -show-inputs -show-outputs"""
        def check(code,name,success):
            s=yosys(code)
            status='no model found: SUCCESS!' if success else 'model found: FAIL!'
            need(status in s,s[-1550:])
            (out/(name+".txt")).write_text(s[s.index("Solving problem with"):])
        check(proof,"identity",True)
        control=(d/"pin_gate.sv").read_text().replace("enrolled==FUSE","1'b1")
        (d/"unbound.sv").write_text(control)
        check(proof.replace("pin_gate.sv","unbound.sv")+" -set enrolled 218 -set-at 6 blink 1","unbound",False)
        archive=HOME/"evidence"
        for name in ("recovery_check.sv","pair_check.sv"):
            shutil.copyfile(HOME/name,d/name)
        (d/"before.sv").write_text((archive/"before.sv").read_text().replace("module pin_gate","module before_gate"))
        check("""read_verilog -sv seat_reader.sv recovery_check.sv
prep -top recovery_check -flatten
sat -prove bad 0 -show-inputs""","reconstruct",True)
        check("""read_verilog -sv seat_reader.sv before.sv pin_gate.sv pair_check.sv
prep -top pair_check -flatten
async2sync; opt; check -assert
sat -seq 10 -set-init-zero -set-at 1 main_ok 0 -prove mismatch 0 -show-inputs""","equivalent",True)
        src="read_verilog -sv seat_reader.sv pin_gate.sv witness_spi.sv last_pulse.sv\n"
        yosys(src+"prep -flatten -top last_pulse; opt; check -assert; write_json whole.json")
        result=dict(inputs={f.name:sha(f) for f in files},cones=pins(d/"whole.json"))
        if lib is None:
            (out/"audit.json").write_text(json.dumps(result,indent=2))
            return
        need(sha(lib)=="8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1","library")
        shutil.copyfile(lib,d/"cells.lib")
        result["estimates"]={}
        for mod in ["pin_gate","witness_spi","last_pulse"]:
            log=yosys(src+f"""synth -top {mod} -flatten -noabc -nofsm
dfflibmap -liberty cells.lib
abc -exe {os.environ.get("ABC","berkeley-abc")} -liberty cells.lib
clean; stat -liberty cells.lib
write_json mapped.json""")
            nets=json.loads((d/"mapped.json").read_bytes())["modules"][mod]
            kinds=Counter(c['type'] for c in nets["cells"].values())
            need(not any(k.startswith('$') for k in kinds),kinds)
            result["estimates"][mod]=dict(cells=sum(kinds.values()),registers=sum(v for k,v in kinds.items() if k.startswith('DFF')),
                area_um2=float(re.search(r'Chip area for module [^:]+: ([\d.]+)',log)[1]))
        (out/"audit.json").write_text(json.dumps(result,indent=2)+"\n")
        print("PASS",result["estimates"])
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]) if len(sys.argv)>2 else None)
