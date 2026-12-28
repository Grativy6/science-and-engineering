"""Specialize only the two seal-state transitions in the working blink reader.
The approval and raw veto logic keeps clocking on every wall edge.
"""
from bell_root import assemble as original,HERE,ROOT as BELL,sha,execute,change,text,need,save,pins
from echo_build import prepare,SHIFT
from pathlib import Path
import tempfile,sys
ROOT=SHIFT/"store-01"
def assemble(d):
    files=original(d)
    modified=[]
    for name in files:
        new=name
        if Path(name).name in ("bell.sv","quiet_job.sv","quiet_review.sv","hold_roles_tap.sv","hold_interlock.sv","hold_still_ember.sv"):
            s=text(d/name)
            if name=="bell.sv":
                s=change(s,"module local_bell #(parameter integer MODE=0)(","module local_bell #(parameter integer MODE=0)(\n    input wire seal_done,")
            else:
                # All these modules already forward the matching ports
                # through .* except for the explicitly wired socket.
                tag="input wire clk,"
                amount=s.count(tag)
                need(amount==(2 if name.endswith("still_ember.sv") else 1),name)
                s=s.replace(tag,"input wire seal_done,\n    "+tag)
            if name.endswith("hold_interlock.sv"):
                s=change(s,"hold_home protected_side(","hold_home protected_side(.seal_done(seal_done),")
            if name.endswith("quiet_review.sv"):
                s=change(s,"SEAL:state<=VERIFY;","SEAL:if(seal_done)state<=VERIFY;")
            if name.endswith("hold_still_ember.sv"):
                s=change(s,"SEAL:begin","SEAL:if(seal_done)begin")
            new="step_"+Path(name).name
            (d/new).write_bytes(s.encode())
        modified.append(new)
    for file in ("ink_store.sv","ink_top.sv"):
        (d/file).write_bytes((HERE/file).read_bytes())
        modified.append(file)
    return modified
if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="slot-") as wd:
        d=Path(wd);files=assemble(d)
        print(execute(d,"iverilog","-g2012","-Wall","-s","ink_top","-o","sim",*files))
