"""Check every interval, stride, prefix field and endpoint with the original verifier."""
from assemble import compiled,main,need,json,run

def test(tmp,bits):
    tmp.mkdir()
    exe=compiled(tmp,bits,"inspect","scan.cpp")
    result=json.loads(run(tmp,exe))
    need(result["walk_done"]==sum(result["ticks"])+1,"tick accounting")
    need(sum(result["counts"])==result["blocks"],"blocks")
    print("PASS",result,flush=True)
    return result

if __name__=="__main__":main(test)
