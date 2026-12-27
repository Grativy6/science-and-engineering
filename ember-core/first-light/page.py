"""Turn the recorded timings into an offline, data-only timing player."""
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
SOURCE=json.loads((HERE/"results.json").read_bytes())


def read(s):
    return SOURCE[s]


def page():
    cases=[]
    for scan,bench,cut in zip(read("final-build"),read("measure"),read("cuts")):
        times=bench["trials"]
        arm=cut["recovery_arm"]
        assert scan["bits"]==bench["bits"]==cut["bits"]
        assert len(times)==(11 if scan["bits"]==32 else 12)
        assert scan["walk_done"]+43==arm and sum(scan["ticks"])+1==scan["walk_done"]
        assert all(1<t["match"]<=t["scan"]==scan["walk_done"] and
                   t["decoded"]==arm-1 and t["armed"]==arm and
                   t["request"]==arm+1 and t["reply"]==arm+9 for t in times)
        assert cut["at_last_edge"]==[3,None] and cut["identical_prefix"]==8
        assert cut["abandoned_at"]==times[0]["match"] and cut["writes"]==1
        cases.append(dict(scan=scan,tests=times,cuts=cut))
    assert len(cases)==2
    template=(HERE/"scope.html.in").read_text(encoding="utf8")
    assert template.count("%%TIMES%%")==1
    return template.replace("%%TIMES%%",json.dumps(cases,separators=(",",":")))


if __name__=="__main__":
    out=page()
    if sys.argv[1:]==["--check"]:
        if (HERE/"First-Light.html").read_text(encoding="utf8")!=out:raise ValueError("stale player")
        print("PASS linked clock receipts, 23 starts, both cuts and waveform player")
    elif len(sys.argv)==2:
        with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:f.write(out)
    else:raise SystemExit("Pass a fresh output path or --check")
