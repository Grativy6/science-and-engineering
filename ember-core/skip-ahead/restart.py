"""Run the original cold-boot and interruption drivers on the new schedule."""
from assemble import compiled,run,cases,need,main,json

def replay(tmp,bits):
    tmp.mkdir()
    traces=[]
    unit=compiled(tmp,bits,"first_light","wake.cpp")
    for name,key in cases(bits):
        r=json.loads(run(tmp,unit,data=str(key)+"\n"))
        need(r["id"]==key and r["scan"]+42==r["decoded"]==r["armed"]-1,"decode deadline")
        need(r["request"]==r["armed"]+1 and r["reply"]==r["armed"]+9,"authorization")
        traces.append(dict(r,case=name))
        print("PASS",bits,name,r["match"],r["armed"],r["reply"],flush=True)
    need({v["mode"] for v in traces}==set(range(9)),"modes")
    need(len({v["armed"] for v in traces})==1,"different valid deadlines")
    # Recompile the cut test in its own scratch directory.
    fault=tmp/"cuts";fault.mkdir()
    unit=compiled(fault,bits,"first_light","interruption.cpp")
    cuts=json.loads(run(fault,unit))
    need(cuts["recovery_arm"]==traces[0]["armed"] and cuts["writes"]==1,"recovery")
    need(cuts["delayed_arm"]==cuts["recovery_arm"]+9 and
         cuts["fault_tick"]==cuts["decoded"] and cuts["at_last_edge"]==[3,None],"late evidence")
    print("PASS",cuts,flush=True)
    return dict(bits=bits,trials=traces,cuts=cuts)

if __name__=="__main__":main(replay)
