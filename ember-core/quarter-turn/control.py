"""Compare post-edge work traces in a temporary file. Also exercise resets and vetoes."""
from quarter import *


def probe(src):
    top=src/"top.sv"
    # Observe aligned logical work. The physical storage banks differ.
    s=change(read(top),"    output wire match_here,","""    output wire [1279:0] observed,
    output wire raw_ok,raw_bad,match_here,""")
    s=change(s,"    wire awake=reset_n","""    assign raw_ok=candidate;
    assign raw_bad=fault;
    assign observed=1280'({stage,private_stage,match_here,finished,emit,emit?item:253'd0,
        scanner.phase,scanner.chosen,scanner.step,scanner.spent,scanner.low,
        scanner.line,scanner.expand,scanner.skip_now,scanner.poisoned,
        decoder.bad,decoder.selected,decoder.cursor,decoder.quot,decoder.rem,
        decoder.count,decoder.phase_index,decoder.within_row,decoder.first_w,decoder.last_w,
        decoder.winner,decoder.family_index,decoder.k,decoder.rel,decoder.lane,seek,
        candidate,fault,cert});
    wire awake=reset_n""")
    top.write_text(s,encoding="utf8")


def test(tmp,bits,rate):
    unit=build(tmp,bits,rate,HERE/"control.cpp",probe)
    keys=[e["id"] for row in rows[bits-32] for e in row["examples"]]
    data=f"{int(rate)} "+' '.join(str(j) for j in timebook(bits,rate).values())+"\n"+' '.join(map(str,keys))+'\n'
    r=json.loads(old.run(tmp,unit,data=data))
    need(r["comparisons"]==48*timebook(bits,rate)["work"] and r["cuts"]>0 and r["written"]==1,"coverage")
    print("PASS",r,flush=True)
    return r


if __name__=="__main__":
    rows=json.loads(Path(sys.argv.pop(1)).read_bytes())
    run_all(test)
