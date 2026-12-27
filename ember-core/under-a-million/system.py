"""Run the existing firmware oracle and unmodified First Light clock drivers."""
from compare import variants
from linker import compiled,run,cases,need,main,json

def test(tmp,bits,lanes):
    traces=[]
    unit=compiled(tmp,bits,lanes,"first_light","wake.cpp")
    deadline=420+(42 if bits==32 else 45)
    for name,key in cases(bits):
        r=json.loads(run(tmp,unit,data=str(key)+"\n"))
        need(r["id"]==key and r["scan"]+deadline==r["decoded"]==r["armed"]-1,"decode deadline")
        need(r["request"]==r["armed"]+1 and r["reply"]==r["armed"]+9,"request boundary")
        traces.append(dict(r,case=name))
        print("PASS",bits,name,r["match"],r["armed"],r["reply"],flush=True)
    need({v["mode"] for v in traces}==set(range(9)),"modes")
    need(len({v["armed"] for v in traces})==1,"timing variance")
    need(traces[0]["armed"]<1000000 and traces[0]["reply"]<1000000,"strict user target")
    cut_test=compiled(tmp/"cuts",bits,lanes,"first_light","interruption.cpp")
    cuts=json.loads(run(tmp/"cuts",cut_test))
    need(cuts["recovery_arm"]==traces[0]["armed"] and cuts["writes"]==1,"recovery")
    need(cuts["delayed_arm"]==cuts["recovery_arm"]+9 and
         cuts["fault_tick"]==cuts["decoded"] and cuts["at_last_edge"]==[3,None],"late veto")
    print("PASS",cuts,flush=True)
    return dict(bits=bits,lanes=lanes,trials=traces,cuts=cuts)

if __name__=="__main__":variants(test)
