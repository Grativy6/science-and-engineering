"""Clocked wrap, crash, missing-store and paired-history checks."""
from laps import HERE,prepare,main,call,require,numbers
import shutil

def test(tmp):
    files=prepare(tmp)
    shutil.copyfile(HERE/"fault_tb.sv",tmp/"fault_tb.sv")
    call(tmp,"iverilog","-g2012","-Wall","-s","fault_tb","-o","sim",*files,"fault_tb.sv")
    out=call(tmp,"vvp","sim")
    records=numbers(out,"ROW")
    twins=numbers(out,"TWIN")
    totals=numbers(out,"TOTAL")
    require(twins==[[0,0,1,1],[1,1,0,1]],"negative control")
    require(len(records)==84,"control traces")
    for j,row in enumerate(records):
        mode,n=divmod(j,21)
        which,t,state,mask,checked,erase,generation,traffic,ready,fault=row
        require((mode,n)==(which,t),"order")
        if mode==0:
            require(mask==64-(1<<min(n//2,6)),"erase order")
            require(checked==((1<<min(max(n-1,0)//2,6))-1) if n<16 else checked==0,"readback order")
            require(generation==65535*int(n<14),"generation")
            require(not fault,"unexpected fault")
        else:
            require(generation==65535 and fault==int(n>=[0,8,7,14][mode]),"hold")
    cut_count=64*sum(21+i+j for i in (0,2) for j in (0,3))
    require(totals==[[64*64,63*64,cut_count,cut_count-7*4*64,7*4*64,6*155,6*14]],"sweep size")
    print("PASS",totals,twins,flush=True)
    return dict(rows=records,twins=twins,counts=totals[0])

if __name__=="__main__":main(test)
