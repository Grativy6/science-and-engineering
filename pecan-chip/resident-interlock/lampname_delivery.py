"""Verify real Ed25519 signatures first. Feed the resulting facts to a clocked receiver."""
from lampname_keys import *
from collections import Counter
import functools
def packet_store(rows,pub):
    pins=pub["pins"];keys=enroll(pins)
    need(pub["reader"]==READER.hex(),"reader")
    valid={};extra={}
    need(set(pub["receipts"])=={k for k,r in rows.items() if r["local"]},"coverage")
    for k,signatures in pub["receipts"].items():
        for slot,(sig,msg) in enumerate(zip(signatures,rows[k]["local"],strict=True),1):
            body=encode(msg)
            need(identify(keys,body,bytes.fromhex(sig))==slot and decode(body)==unpack(msg),("signature",k))
            valid[(k,slot)]=(body.hex(),sig)
    for w in (1,2):
        p,s=pub["replacements"][str(w)];body=valid[(f"{w}/one",w)][0]
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(p)).verify(bytes.fromhex(s),bytes.fromhex(body))
        need(p not in pins and not identify(keys,bytes.fromhex(body),bytes.fromhex(s)),"spare")
        extra[w]=(body,s)
    return keys,valid,extra
def build(base):
    rows=add_twins(base,capture(base))
    pub=json.loads((base/"enrollment/public.json").read_bytes())
    keys,packets,spares=packet_store(rows,pub)
    @functools.lru_cache(None)
    def inspect(packet):
        msg,sig=map(bytes.fromhex,packet)
        signed=identify(keys,msg,sig)
        t,w,source,observed=decode(msg) or (0,0,0,0)
        return signed,t,w,source,observed
    tests={}
    def add(label,key,actions,context=None):
        r=rows[key];n=r["target"];nonce=int(r["nonce"],16)
        if context is not None:nonce=context
        need(label not in tests,label)
        # Input order matches lampname_trial.sv. First clock resets, then
        # the old vote and actual request. Later pin changes are irrelevant.
        vector=[];results=[];deliveries=[]
        def tick(run,arm,request,cancel,offer,who,signed=0,source=0,target=0,returned=0,code=0):
            vector.append(f"{run} {arm} {request} {cancel} {offer} {who} {signed} {source} {target} {nonce:032x} {returned:032x} {code:x}")
        have={};active=bool(r["arm"] and r["request"])
        tick(0,0,0,0,0,0);tick(1,r["arm"],0,0,0,n);tick(1,0,r["request"],0,0,n)
        for action in actions:
            if isinstance(action,str):
                need(action in ("cancel","reset","idle"),action)
                if action=="reset":active=False;have.clear()
                if action=="cancel":active=False
                tick(int(action!="reset"),0,0,int(action=="cancel"),0,3-n)
                deliveries.append(dict(control=action))
                results.append((False,dict(have)));continue
            signed,t,w,src,obs=inspect(action)
            reason=("unverified" if not signed else "wrong ID" if signed!=src else
                    "closed" if not active else "old turn" if t!=nonce else
                    "wrong request" if w!=n else "duplicate" if signed in have else "accepted")
            take=reason=="accepted"
            if take:have[signed]=obs
            tick(1,0,0,0,1,3-n,signed,src,w,t,obs)
            # A reply's claimed tag never selects its verification key.
            deliveries.append(dict(body=action[0],sig=action[1],key=signed,name=src,word=obs,
                                   reason=reason,turn=f"{t:032x}"))
            results.append((take,dict(have)))
        tests[label]=dict(id=len(tests),trial=r["id"],w=n,nonce=f"{nonce:032x}",actions=deliveries,
                          expect=results,vectors=vector)
    for k,r in rows.items():
        actions=[packets[k,i] for i in (1,2)] if r["local"] else ["idle"]
        add(k,k,actions)
    for n in (1,2):
        stem=f"{n}/";real=stem+"one";other=3-n
        a,b=packets[real,1],packets[real,2]
        right=packets[real,n];partner=packets[real,other]
        def test(name,actions,k=real,context=None):add(stem+name,k,actions,context)
        def change_packet(packet,index,delta):
            raw=bytearray.fromhex(packet[0]);raw[index]^=delta
            return raw.hex(),packet[1]
        test("reverse",[b,a])
        test("repeat",[right,right])
        test("retry",[right,right,partner,right])
        test("oldpair",[a,b],stem+"whole")
        test("half",[right,packets[stem+"whole",other]])
        test("swapkey",[spares[n],partner])
        test("label",[change_packet(right,-1,96),partner])
        test("altered",[change_packet(right,-1,1),partner])
        test("unplug",[right,"idle"])
        test("cancelled",[right,"cancel",partner])
        test("restart",[right,"reset",partner])
        test("renew",[right,"reset",a,b])
        test("wrongcontext",[a,b],real,int(rows[stem+"normal"]["nonce"],16))
        test("replaced",[spares[n],right,partner])
        test("quietreverse",[packets[stem+"veto",2],packets[stem+"veto",1]],stem+"veto")
        test("closed",[a,b],stem+"owner")
        test("otherturn",[packets[f"{other}/one",1],packets[f"{other}/one",2]])
    return pub,tests
def stimuli(tests):
    return "".join(f'{v["id"]} {len(v["vectors"])}\n'+"\n".join(v["vectors"])+"\n" for v in tests.values())
def evaluate(raw,tests):
    logs=[[] for t in tests];finish=False
    for line in raw.splitlines():
        if line.startswith("read "):
            _,i,j,*v=line.split();seq=logs[int(i)]
            need(int(j)==len(seq),"order");seq.append(list(map(int,v)))
        if line.startswith("PASS "):finish=int(line.split()[1])==len(tests)
    need(finish,"full replay")
    counts=Counter()
    for k,r in tests.items():
        seq=logs[r["id"]];n=r["w"]
        need(len(seq)==len(r["vectors"]) and not any(any(v[:6]) for v in seq[:3]),(k,"pre"))
        for j,((take,have),q) in enumerate(zip(r["expect"],seq[3:],strict=True)):
            done=len(have)==2
            result=done and have[n]==9 and have[3-n]==0
            need(q[:6]==[take,sum(have),have.get(1,0),have.get(2,0),done,result],(k,j,q))
        r["log"]=seq[3:]
        counts["tests"]+=1;counts["cycles"]+=len(seq)
        counts["complete"]+=seq[-1][4];counts["match"]+=seq[-1][5]
    for n in (1,2):
        def last(label):return tests[f"{n}/{label}"]["log"][-1]
        for ok in ("one","reverse","retry","replaced","reflection","normal","later"):
            need(last(ok)[5],(n,ok))
        for no in ("other","veto","oldpair","whole","twins","dark","together","unplug","closed","swapkey","repeat","half","cancelled","renew","restart","wrongcontext","otherturn","label","altered"):
            need(not last(no)[5],(n,no))
        need(last("twins")[2:6]==[9,9,1,0] and last("oldpair")[1]==0,"pairs")
    return dict(counts)
def run(out,base):
    out.mkdir();pub,tests=build(base)
    with tempfile.TemporaryDirectory(prefix="lamp-reader-") as tmp:
        d=Path(tmp);fs=["lampname.sv","lampname_trial.sv"]
        for n in fs:(d/n).write_bytes((HERE/n).read_bytes())
        (d/"delivery.txt").write_text(stimuli(tests))
        execute(d,"iverilog","-g2012","-s","lampname_trial","-o","sim",*fs)
        raw=execute(d,"vvp","sim");(out/"verdicts.txt").write_text(raw)
        nums=evaluate(raw,tests)
        save(out/"checked.json",dict(inputs=pins(d,fs+["delivery.txt"]),public=sha(base/"enrollment/public.json"),stats=nums))
        print("PASS",nums)
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),ROOT)
