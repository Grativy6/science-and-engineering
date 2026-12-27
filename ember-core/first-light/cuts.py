"""Interrupt a real boot and a real write. No trajectory data is injected."""
from build import build,main,run,need,json
from measure import DUT

def test(tmp,bits):
    unit=build(tmp,bits,"first_light",DUT+["interruption.cpp"])
    r=json.loads(run(tmp,unit))
    need(r["fault_tick"]==r["decoded"]==r["recovery_arm"]-1,"deadline")
    need(r["delayed_arm"]==r["recovery_arm"]+9,"stale controls")
    print("PASS",r,flush=True)
    return r

if __name__=="__main__":main(test)
