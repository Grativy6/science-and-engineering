"""Independent solver checks and arithmetic dependency walk."""
from reference import main,prepare,SOURCES,READS,need,call
import json

def run(tmp):
    files=prepare(tmp,SOURCES+["checks.sv"])
    intro="read_verilog -sv "+" ".join(files)+"; "
    claims=[("policy_check","-verify -prove bad 0","no model found: SUCCESS!"),
            ("check_release","-verify -seq 16 -set-at 1 reset_n 0 -prove bad 0","no model found: SUCCESS!"),
            ("check_release","-falsify -seq 12 -set-at 1 reset_n 0 -prove success 0","model found: FAIL!")]
    verified=[]
    for top,q,want in claims:
        setup="prep -top "+top+" -flatten; memory_map; async2sync; opt; check -assert; sat "
        out=call(tmp,"yosys","-Q","-p",intro+setup+q)
        need(want in out,out[-1200:])
        print("PASS",top,q,flush=True)
        verified.append(dict(top=top,query=q,verdict=want))
    # Deliberately expose ALL operands to each named formula. Constant
    # folding and backward reachability check which sources can contribute.
    # This catches a new dependency even if someone forgot to add it to uses.
    rows=[]
    for j in range(6):
        text=f"""module audit(input wire [159:0] data,output wire [39:0] result);
        library_math m(data,10'h3ff,1'b1,3'd{j},result);endmodule"""
        (tmp/"audit.sv").write_text(text)
        call(tmp,"yosys","-Q","-p",intro+"read_verilog -sv audit.sv; prep -top audit -flatten; opt; check -assert; write_json audit.json")
        net=json.loads((tmp/"audit.json").read_bytes())["modules"]["audit"]
        edges={}
        for cell in net["cells"].values():
            dirs=cell["port_directions"];conn=cell["connections"]
            need(set(dirs)==set(conn) and all(d in ("input","output") for d in dirs.values()),"opaque cell")
            before={n for k,v in conn.items() if dirs[k]=="input" for n in v if type(n)==int}
            for k,bits in conn.items():
                if dirs[k]=="output":
                    for n in bits:
                        if type(n)==int:edges.setdefault(n,set()).update(before)
        queue=list(net["ports"]["result"]["bits"]);seen=set()
        while queue:
            bit=queue.pop()
            if bit in seen:continue
            seen.add(bit);queue.extend(edges.get(bit,()))
        sources=[i for i,v in enumerate(net["ports"]["data"]["bits"]) if v in seen]
        actual=sorted({i//16 for i in sources})
        need(tuple(actual)==READS[j] and not any(i%16>=10 for i in sources),(j,actual))
        rows.append(actual)
    print("PASS actual formula dependencies",rows)
    return dict(checks=verified,dependencies=rows)
if __name__=="__main__":main(run)
