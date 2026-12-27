"""Test every original combination with a second direct physical-formula oracle."""
from assemble import PREV,HERE,build,main,run,json,need

def test(tmp,bits):
    unit=build(tmp,bits,"probe",list(map(str,[PREV/"format.svh",HERE/"skip.sv",
                                              HERE/"probe.sv",HERE/"enumerate.cpp"])))
    data=json.loads(run(tmp,unit))
    need(data["groups"]==21574 and data["phases"]==54642,"groups")
    print("PASS",bits,data["totals"],data["ticks"],data["empty_before_test"],flush=True)
    return data

if __name__=="__main__":main(test)
