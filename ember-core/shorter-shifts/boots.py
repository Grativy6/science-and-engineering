"""Time real reset-to-reply edges, examine interruptions and compare the four builds."""
from compose import CONFIGS, TARGETS, old, compiled


def boot(work, bits, lanes):
    binary = compiled(work, bits, lanes, "first_light", "wake.cpp")
    trials = []
    for name, key in old.cases(bits):
        v = old.json.loads(old.run(work, binary, data=f"{key}\n"))
        old.need(v["id"] == key and v["scan"]+420+(42 if bits == 32 else 45) ==
                 v["decoded"] == v["armed"]-1, "restoration")
        old.need(v["request"] == v["armed"]+1 and v["reply"] == v["armed"]+9, "strobe")
        trials.append(dict(v,case=name))
    old.need(len(trials) == (11 if bits == 32 else 12), "driver coverage")
    old.need({v["mode"] for v in trials} == set(range(9)), "modes")
    old.need(len({v["armed"] for v in trials}) == 1, "variable deadline")
    at = trials[0]["armed"]
    if (bits,lanes) in TARGETS:
        old.need(at < 500000 and at+9 < 500000, "missed target")
    binary = compiled(work/"cuts", bits, lanes, "first_light", "interruption.cpp")
    cuts = old.json.loads(old.run(work/"cuts",binary))
    old.need(cuts["recovery_arm"] == at and cuts["writes"] == 1 and cuts["delayed_arm"] == at+9, "cut")
    old.need(cuts["fault_tick"] == cuts["decoded"] == at-1 and cuts["at_last_edge"] == [3,None], "stop")
    print("PASS", bits, lanes, len(trials), "armed", at, "reply", at+9, "cuts", cuts, flush=True)
    return dict(bits=bits, lanes=lanes, trials=trials, cuts=cuts)


if __name__ == "__main__":
    import tempfile, sys
    from pathlib import Path
    with tempfile.TemporaryDirectory(prefix="fold-boot-") as root:
        data = [boot(Path(root)/f"{b}-{n}",b,n) for b,n in CONFIGS]
    if len(sys.argv) == 2:
        with open(sys.argv[1],"x",encoding="utf8") as out:
            old.json.dump(data,out,indent=1)
