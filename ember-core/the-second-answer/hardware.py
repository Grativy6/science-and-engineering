"""Compile the owner-side memory fixture and clock the actual combined controllers."""
import json
from pathlib import Path
import shutil
import struct
import subprocess as sp
import sys
import tempfile

from knowledge import HERE, Policy, ROOT, NAMES, require


def run(tmp, *cmd):
    p = sp.run(cmd, cwd=tmp, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=290)
    if p.returncode:
        raise RuntimeError(p.stdout[-1600:])
    return p.stdout


def compile_guard(tmp):
    files = ("../three-bits-home/tray.sv", "../lending-library/recipes.sv",
             "../lending-library/librarian.sv", "second_answer.sv", "bench.cpp")
    names = []
    for f in files:
        dst = tmp/Path(f).name
        shutil.copyfile(HERE/f, dst)
        names.append(dst.name)
    log = run(tmp, "verilator","--cc","--exe","--build","-j","1",
              "--top-module","second_answer","-Wno-fatal","-CFLAGS","-std=c++17",*names)
    warnings = [s for s in log.splitlines() if s.startswith("%Warning")]
    require(all(s.startswith("%Warning-WIDTHEXPAND: recipes.sv:") for s in warnings), warnings)
    print("Build warnings in prior recipes only (integer widening)",len(warnings))


def setup(tmp):
    p = Policy()
    require(len(p.states)-1==4117 and max(len(c.keys()-{-1}) for row in p.rows[1:] for c in row)<512,
            "state or search width")
    heads, pairs = p.rom()
    (tmp/"heads.bin").write_bytes(heads)
    (tmp/"pairs.bin").write_bytes(pairs)
    compile_guard(tmp)
    return p,len(heads),len(pairs)


def exercise(tmp):
    p,head_size,pair_size = setup(tmp)
    total = sends = 0
    with (tmp/"trials.bin").open("xb") as f:
        for sid, group in enumerate(p.states[1:], 1):
            for u in group:
                for q in range(7):
                    shown, dest = p.step(sid,q,u)
                    f.write(struct.pack("<6H", sid, u//7, 1+u%7, q, shown & 65535, dest))
                    sends += int(shown>=0)
                    total += 1
    # A cold reboot at every boundary of the first transaction. Issue each
    # possible later question without altering the snapshot or audience.
    fixtures = [(0,6),(1,7),(17,6),(255,1),(255,7)]
    lost = 0
    with (tmp/"cuts.bin").open("xb") as f:
        for n,k in fixtures:
            u = 7*n+k-1
            for a in range(7):
                shown, dest = p.step(ROOT,a,u)
                for b in range(7):
                    earlier, old = p.step(ROOT,b,u)
                    later, new = p.step(dest,b,u)
                    lost += int(dest!=ROOT)
                    f.write(struct.pack("<10H", n,k,a,shown & 65535,dest,b,
                                        earlier & 65535,old,later & 65535,new))
    result = json.loads(run(tmp, str(tmp/"obj_dir"/"Vsecond_answer")))
    require(result["clear"]==sends and sends+result["held"]==total==346157,"trial coverage")
    require(result["committed_without_strobe"]==lost and result["cuts"]==17*49*len(fixtures),"cuts")
    require(result["withdrawals"]==16*(1+2+2+2+3+4+6) and result["wrong_confirmations"]==49
            and result["stops"]==result["binding_losses"]==112,"control coverage")
    require(result["invalid_memory_ids"]==8192-4117, "blank state coverage")
    for n,k,cmds in [(17,6,[0,99,1,2,3]),(17,6,[10,1,0]),(17,6,[20,1,2]),
                     (1,7,[1,99,2]),(0,6,[0,2,1]),(255,1,[6,4,5])]:
        outcome = sp.check_output([tmp/"obj_dir"/"Vsecond_answer","--panel"],cwd=tmp,
                    text=True,timeout=20,input=" ".join(map(str,[n,k]+cmds))).splitlines()
        sid = ROOT
        predicted = []
        for x in cmds:
            shown = 65536
            if x!=99:
                reply,dest = p.step(sid,x%10,n*7+k-1)
                if x//10!=1:sid = dest
                if x//10==0:shown = reply & 65535
            predicted.append(f"{shown} {sid}")
        require(outcome==predicted, ("owner panel",cmds,outcome,predicted))
    print("PASS compiled controllers",result,flush=True)
    print("PASS six owner sessions with sequential traffic, outages and restart")
    return dict(bench=result,cut_fixtures=fixtures,header_bytes=head_size,entry_bytes=pair_size)


def label(q,v):
    if v==65535:return "Held"
    if v==65536:return "No message"
    a,b = divmod(v,256)
    return [f"{v} per tray", f"{a} trays with {b} spare places", f"{v} trays",
            f"{v} spare places",f"{a} crates with {b} free tray slots",f"{v} g",
            f"{a} crates billed at {b} kg"][q]


def panel(tmp):
    print("The Second Answer | one simulated recipient and a fixed inventory")
    print("Building the chip model in temporary storage...",flush=True)
    p,_,_ = setup(tmp)
    print("Owner console. Each session starts a separate experiment. All seven uses enabled.")
    value = input("Peaches 0-255 and places 1-7 [17 6] > ").strip() or "17 6"
    if len(value.split())!=2 or not all(s.isdecimal() for s in value.split()):return
    n,k = map(int,value.split())
    if not (0<=n<=255 and 1<=k<=7):return
    with sp.Popen([tmp/"obj_dir"/"Vsecond_answer","--panel"],cwd=tmp,
            text=True,stdin=sp.PIPE,stdout=sp.PIPE) as proc:
        print(n,k,file=proc.stdin,flush=True)
        print("  ".join(f"{i} {name}" for i,name in enumerate(NAMES)))
        print("R  Reboot    Q  Quit    Try 0 then 1 then 2.")
        while True:
            choice = input("Propose > ").strip().lower()
            if choice=="q":break
            if choice=="r":
                x,q = 99,0
            elif choice in list("0123456"):
                q = int(choice)
                cmd = input(f"Confirm {NAMES[q]}? Y send / B cut before save / A cut after save / Enter cancel > ").lower()
                if cmd not in ("y","b","a"):continue
                x = q+10*["y","b","a"].index(cmd)
            else:continue
            print(x,file=proc.stdin,flush=True)
            seen,sid = map(int,proc.stdout.readline().split())
            print("Recipient |",label(q,seen))
            print("Private   | saved ID",sid,"covers",len({u//7 for u in p.states[sid]}),"possible counts")
        proc.stdin.close()
        require(proc.wait(timeout=5)==0,"panel")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="second-answer-") as td:
        if sys.argv[1:]==["--panel"]:
            try:
                panel(Path(td))
            except (EOFError, KeyboardInterrupt):
                print("Session ended.")
            raise SystemExit
        data = exercise(Path(td))
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(data,f,indent=1)
