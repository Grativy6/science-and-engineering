"""Expand logical members on test pins without advancing the simulated clock."""
from link import compiled,main,need,json,run

def test(tmp,bits):
    unit=compiled(tmp,bits,"inspect","check.cpp")
    r=json.loads(run(tmp,unit))
    need(sum(r["ticks"])+1==r["walk_done"],"schedule")
    need(sum(r["counts"])==r["blocks"],"logical count")
    need(r["physical"][6]+r["physical"][7]==r["tray_batches"],"tray count")
    print("PASS",r,flush=True)
    return r

if __name__=="__main__":main(test)
