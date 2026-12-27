"""Time real reset-to-reply edges, examine interruptions and compare the two builds."""
from doors import old, build, REPLAY, both, layout


def boot(work,bits):
    lanes=1
    binary = build(work, bits, "wake.cpp")
    trials = []
    for name, key in old.cases(bits):
        v = old.json.loads(old.run(work, binary, data=f"{key}\n"))
        old.need(v["id"] == key and v["scan"]+REPLAY[bits]+(42 if bits == 32 else 45) ==
                 v["decoded"] == v["armed"]-1, "restoration")
        old.need(v["request"] == v["armed"]+1 and v["reply"] == v["armed"]+9, "strobe")
        trials.append(dict(v,case=name))
    old.need(len(trials) == (11 if bits == 32 else 12), "driver coverage")
    old.need({v["mode"] for v in trials} == set(range(9)), "modes")
    old.need(len({v["armed"] for v in trials}) == 1, "variable deadline")
    need_both={v["id"]>=layout()[bits-32][7] for v in trials}
    old.need(need_both=={True,False},"missing route")
    for v in trials:
        v["route"]=sum(v["id"]>=k for k in layout()[bits-32])
    at = trials[0]["armed"]
    old.need(at < 4096 and at+9 < 4096, "missed target")
    binary = build(work/"cuts", bits, "interruption.cpp")
    cuts = old.json.loads(old.run(work/"cuts",binary))
    old.need(cuts["recovery_arm"] == at and cuts["writes"] == 1 and cuts["delayed_arm"] == at+9, "cut")
    old.need(cuts["fault_tick"] == cuts["decoded"] == at-1 and cuts["at_last_edge"] == [3,None], "stop")
    print("PASS", bits, lanes, len(trials), "armed", at, "reply", at+9, "cuts", cuts, flush=True)
    return dict(bits=bits, lanes=lanes, trials=trials, cuts=cuts)


if __name__=="__main__":
    both(boot)
