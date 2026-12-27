"""Reproduce the moving pair experiment, or run the interactive owner terminal."""
import json
from pathlib import Path
import struct
import subprocess as sp
import sys
import tempfile
from toolchain import HERE,build

sys.path.insert(0,str(HERE.parent/"the-second-answer"))
from closure import oracle
from knowledge import require, NAMES, WORDS

HELD=65535
QUIET=65536
ACTIONS={"+1":8,"+2":9,"+3":10,"-1":11,"-2":12,"-3":13}
MOVES={v:int(k) for k,v in ACTIONS.items()}


def enroll(n,k):
    require(0<=n<=255 and 1<=k<=7,"new inventory")
    return n-(n%2),k,n%2


def pack(s):
    low,k,member=s
    return 512*k + 256*member + low


def predict(s,q):
    low,k,member=s
    if q==99:return QUIET,s
    if q in MOVES:
        nxt=low+MOVES[q]
        return (1,(nxt,k,member)) if 0<=nxt<=254 else (HELD,s)
    one=WORDS[low*7+k-1][q]
    two=WORDS[(low+1)*7+k-1][q]
    return (one if one==two else HELD),s


def reset_trap():
    before,rolled,rebuilt=[],[],[]
    for n in range(256):
        state=enroll(n,6)
        if predict(state,2)[0]!=3:continue
        before.append(n)
        ok,later=predict(state,8)
        require(ok==1,"+1 expected")
        if predict(later,2)[0]==3:rolled.append(n+1)
        if predict(enroll(n+1,6),2)[0]==HELD:rebuilt.append(n+1)
    require(before==[14,15,16,17] and rolled==[15,16,17,18] and rebuilt==[18],"fresh pair witness")
    return dict(first_three=before,after_one_stable_three=rolled,after_one_new_pair_hold=rebuilt)


def check(exe,tmp):
    table=oracle()
    require(tuple(table)==WORDS,"recipe cross-check")
    with (tmp/"library.bin").open("xb") as f:
        for row in table:f.write(struct.pack("<7H",*row))
    data=json.loads(sp.check_output([exe],cwd=tmp,text=True,timeout=160))
    valid=set()
    replies=observations=moves=clear=blocked=0
    # Prove closure under each public action by coupling the two actual inventories.
    for k in range(1,8):
        for low in range(255):
            both=[(low,k,m) for m in range(2)]
            for s in both:
                # Every base is reachable from an enrolled even base in at most one step.
                a=enroll((low//2)*2+s[2],k)
                require((predict(a,8)[1] if low%2 else a)==s,"reachability")
                valid.add(pack(s))
            for q in list(range(7))+list(MOVES):
                (a,x),(b,y)=[predict(s,q) for s in both]
                require(a==b and x[:2]==y[:2] and x[2]==0 and y[2]==1, "different transcript")
                require(0<=x[0]<255 and x[1]==k,"integer range")
                observations+=1
                if q<7:
                    replies+=2
                    clear+=2*int(a!=HELD)
                else:
                    moves+=2
                    blocked+=2*int(a==HELD)
    require(len(valid)==data["ids"]==3570 and data["invalid"]==4096-len(valid),"word coverage")
    require(replies==24990 and data["rights_trials"]==128*replies,"permission coverage")
    require(data["open_clear"]==clear and data["open_hold"]==replies-clear,"answers")
    require(data["blocked_moves"]==blocked and data["accepted_moves"]==moves-blocked,"moves")
    require(data["cuts"]==moves*6==data["old_word"]+data["new_word"],"power coverage")
    require(data["saved_before_receipt"]==moves-blocked and data["new_word"]==2*(moves-blocked),"cut gap")
    require(data["bad_commands"]==243 and data["control_losses"]==153,"control cases")
    sessions=[(17,6,[0,2,8,99,2,8,2,6,11,2]),(16,6,[0,2,8,99,2,8,2,6,11,2]),
              (0,1,[11,12,8,9,3,1,10,4]),(255,7,[8,13,99,10,9,5]),
              (17,6,[8,99,2,11,2,6,9,12,4]*50)]
    traces=[]
    for n,k,commands in sessions:
        trace=sp.check_output([exe,"--owner"],cwd=tmp,text=True,timeout=15,
                 input=" ".join(map(str,[n,k]+commands))).splitlines()
        s=enroll(n,k)
        expected=[]
        for q in commands:
            msg,s=predict(s,q)
            expected.append(f"{msg} {pack(s)} {s[0]+s[2]}")
        require(trace==expected,"continuous session")
        traces.append([int(line.split()[0]) for line in trace])
    require(traces[0]==traces[1], "initial member exposed")
    print("PASS chip, control, coverage and cuts",data,flush=True)
    print("PASS stable alternative through every supported action",observations,
          "paired edges, longest trial",max(map(len,traces)),flush=True)
    return dict(chip=data,coupled_edges=observations,session_lengths=list(map(len,traces)),
                paired_trace=traces[0],counterexample=reset_trap())


def console(exe,tmp):
    print("Owner view | New independent audience. Use a fresh pairing only before the first answer.")
    spec=input("Peaches 0..255 and capacity 1..7 [17 6] > ").strip() or "17 6"
    if len(spec.split())!=2 or not all(s.isdecimal() for s in spec.split()):return
    n,k=map(int,spec.split())
    if not (0<=n<=255 and 1<=k<=7):return
    print("  ".join(str(i)+" "+name for i,name in enumerate(NAMES)))
    print("+1 +2 +3 to receive, -1 -2 -3 to withdraw, R reboot, Q end")
    with sp.Popen([exe,"--owner"],cwd=tmp,stdin=sp.PIPE,stdout=sp.PIPE,text=True) as proc:
        print(n,k,file=proc.stdin,flush=True)
        while True:
            cmd=input("Action > ").strip().lower()
            if cmd=="q":break
            if cmd in list("0123456"):q=int(cmd)
            elif cmd in ACTIONS:q=ACTIONS[cmd]
            elif cmd=="r":q=99
            else:continue
            if q!=99 and input("Confirm "+(NAMES[q] if q<7 else cmd)+" [y] > ").lower()!="y":continue
            print(q,file=proc.stdin,flush=True)
            out,stored,true=map(int,proc.stdout.readline().split())
            a,b=divmod(out,256)
            value=("Reboot" if out==QUIET else "Held" if out==HELD else "Applied" if q>=8 else
                [f"{out} per tray",f"{a} trays, {b} spare",f"{out} trays",f"{out} spare",
                 f"{a} crates, {b} empty tray slots",f"{out} g",f"{a} crates, {b} kg"][q])
            print("Public  |",value)
            print("Private |",true,"peaches in the pair",stored%256,stored%256+1)
        proc.stdin.close()
        require(proc.wait(timeout=5)==0,"panel exit")


if __name__=="__main__":
    with tempfile.TemporaryDirectory(prefix="moving-pair-") as wd:
        tmp=Path(wd)
        exe=build(tmp)
        if sys.argv[1:]==["--owner"]:
            try:console(exe,tmp)
            except (EOFError,KeyboardInterrupt):print("Session ended.")
            raise SystemExit
        result=check(exe,tmp)
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:json.dump(result,f,indent=1)
