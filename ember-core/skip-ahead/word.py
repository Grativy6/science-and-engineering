"""Two synthetic enrollment inputs sharing a number under different formats."""
from assemble import PREV,compiled,run,json,need,main

WORD=62053906

def test(tmp,bits):
    tmp.mkdir()
    slots=[(62,1),(75,5)] if bits==32 else [(17,3),(35,4)]
    text="".join(f"{n} {k}\n" for n,k in [slots[0]]+slots)
    run(tmp,"g++","-O3","-std=c++17","-fno-jump-tables",str(PREV.parent/"no-catalog"/"owner.cpp"),
        "-o",str(tmp/"owner"))
    enrolled=json.loads(run(tmp,str(tmp/"owner"),str(bits),"--log",data=text))
    need(enrolled["id"]==WORD,"same number")
    need((enrolled["stock"],enrolled["capacity"])==slots[0],"owner")
    spare=[(-n)%k for n,k in slots]
    need(spare[0]==spare[1]==enrolled["answers"][3]==bits-32,"manual check")
    unit=compiled(tmp,bits,"first_light","wake.cpp")
    result=json.loads(run(tmp,unit,data=str(WORD)+"\n"))
    need((result["stock"],result["capacity"])==slots[0],"clocked recovery")
    need(result["job"]==3 and result["result"]==spare[0],"first answer")
    print("PASS",bits,WORD,slots,result["result"],"spare",flush=True)
    return dict(bits=bits,slots=slots,trace=result)

if __name__=="__main__":main(test)
