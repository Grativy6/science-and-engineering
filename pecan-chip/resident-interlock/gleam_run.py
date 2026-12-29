"""Independent light path, local marked edges, readback and directed controls."""
from gleam_root import *
import atlamp_run as old
from collections import Counter
from itertools import product
from functools import lru_cache
# opt: 0 ideal, 1 dead lamp, 2 crossed lamps, 3 both, 4 blocked,
# 5 crossed pickups, 6 stuck light, 7 false pickup, 8 early, 9 repeated.
# link: 1 delay, 2 silent, 3 lost ack, 4 parity, 5 changed, 6 stale,
# 7 missing second read, 8 observer power loss, 9 static old word, 10 entire old exchange, 11 slow reverse path.
STORIES={
 "one":("after",0,0,8,0),"dark":("after",1,0,8,0),"other":("after",2,0,8,0),
 "together":("after",3,0,8,0),"blind":("after",4,0,8,0),"swapeyes":("after",5,0,8,0),
 "lefton":("after",6,0,8,0),"reflection":("after",7,0,8,0),
 "early":("after",8,0,8,0),"double":("after",9,0,8,0),
 "slow":("after",0,2,8,0),"later":("after",0,0,328,0),"moving":("after",0,0,728,0),
 "outside":("after",0,0,1008,0),"hold":("after",0,0,8,1),"mute":("after",0,0,8,2),
 "lost":("after",0,0,8,3),"bit":("after",0,0,8,4),"torn":("after",0,0,8,5),
 "earlyword":("after",0,0,8,6),"gap":("after",0,0,8,7),"power":("after",0,0,8,8),
 "whole":("local",0,0,8,10),"longtrip":("after",0,0,8,11),
 "replayed":("local",0,0,8,9),"normal":("clean",0,0,8,0),"veto":("local",0,0,8,0),
 "owner":("owner",0,0,8,0),"freeze":("pause",0,0,8,0),"oldhigh":("held",0,0,8,0),
 "short":("return",0,0,8,0),"helper":("swap",0,0,8,0),
 "fresh":("after",0,0,16,0),"corrupt":("after",2,0,328,0),
}
WIDTHS=tuple(range(1,34,2))
LIMITS=(0,2,4,8,16,32)
MAIL="time pair raw_eye ready sent incoming received got mail_error record confirmed ack flip".split()
def fixture():
    s=old.fixture().replace("module atlamp_trial","module gleam_trial")
    s=change(s,"    atlamp_reader #(.CUT(KIND)) dut",text(HERE/"gleam_fixture.svh")+"    gleam_top #(.CUT(KIND)) dut")
    s=change(s,'"%d %d %d %d %d %d",t,n,trace,offset,span,halt)==6',
        '"%d %d %d %d %d %d %d %d %d %d %d",t,n,trace,offset,span,halt,optics,threshold,lag,link_mode,person)==11')
    s=change(s,"watch=0;active=0;local_ok=1;","watch=0;active=0;local_ok=1;extra=0;eye=0;history=0;now_slot=0;")
    s=change(s,"                    #(delay_ticks);","                    #(delay_ticks);now_slot=instant;")
    s=change(s,"                    if(settled && first_ready<0)","""                    if(instant>=940 && instant%20==0)
                        $display("mail %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d %0d",
                            t,instant,light_bus,eye,ready_mail,word,incoming,payload,got,mail_error,record,confirmed,returned_ack,flip);
                    if(settled && first_ready<0)""")
    return s
def case(w,key,base,opt=0,d=0,lag=8,link=0,width=None):
    m,seq=old.trial(w,base) if width is None else old.trial(w,"pin",at=width,length=-1)
    return dict(m,key=f"{w}/{key}",base=m["key"],opt=opt,d=d,lag=lag,link=link),seq
def cases():
    for w in (1,2):
        for name,spec in STORIES.items():yield case(w,name,*spec)
        for width,d in product(WIDTHS,LIMITS):
            yield case(w,f"step/{width}/{d}","pin",d=d,width=width)
    # All 1,516 histories from the previous experiment travel unchanged.
    for m,seq in old.cases():
        yield dict(m,key="prior/"+m["key"],base=m["key"],opt=0,d=0,lag=8,link=0),seq
def vectors(items):
    cache={};lines=[]
    for i,(m,seq) in enumerate(items):
        if id(seq) not in cache:cache[id(seq)]=old.vectors([(m,seq)]).split("\n",1)[1]
        fields=[i,len(seq),1,*[m[x] for x in ("at","length","halt","opt","d","lag","link","w")]]
        lines.append(" ".join(map(str,fields))+"\n");lines.append(cache[id(seq)])
    return "".join(lines)
def read(s,items):
    rows=old.read(s,items)
    for z in rows.values():z.update(press_face=z["face"],face=[],saw=[],mail=[])
    for ln in s.splitlines():
        tag,*v=ln.split()
        if tag in ("face","saw","mail"):
            i,*row=map(int,v)
            rows[items[i][0]["key"]][tag].append(row)
    for k,z in rows.items():
        need([q[0] for q in z["mail"]]==list(range(940,1181,20)) and all(len(q)==len(MAIL) for q in z["mail"]),k)
    return rows
def run(out,items,smoke=False):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="gleam-") as tmp:
        d=Path(tmp);files=assemble(d)+["test.sv"]
        (d/"test.sv").write_text(fixture());(d/"events.txt").write_text(vectors(items))
        execute(d,"iverilog","-g2012","-s","gleam_trial","-o","sim",*files)
        raw=execute(d,"vvp","sim",timeout=135)
        (out/"output.txt").write_text(raw)
        if smoke:
            for k,z in read(raw,items).items():
                print(k,z["edges"],z["face"],z["saw"],z["mail"][-1][7:],flush=True)
        else:
            counts,_=parse(raw,items)
            save(out/"summary.json",dict(inputs=pins(d,files+["events.txt"]),stats=counts,trace=digest(raw)))
            print(counts)
def optics_model(m,z):
    # Independent list of optical intervals in fixture time units.
    opt=m["opt"];w=m["w"]
    drive=[[t,w if value else 0] for t,value in z["edges"]]
    face=[q[:] for q in drive]
    if opt in (1,7):face=[]
    if opt in (2,3):face=[[t,(3-w if opt==2 else 3) if k else 0] for t,k in face]
    if opt==6:face=face[:1]
    if opt==8:face=[[-20,w],[-17,0]]+face
    if opt==9:face.extend([[100,w],[103,0]])
    path=drive if opt==7 else [] if opt==4 else face
    sense=[]
    for i in range(0,len(path),2):
        start,v=path[i];end=path[i+1][0] if i+1<len(path) else None
        if end is not None and end-start<=m["d"]:continue
        sense.append([start+m["lag"]+m["d"],3-v if opt==5 else v])
        if end is not None:sense.append([end+m["lag"],0])
    return drive,face,sense
def optical_code(pins,t):
    if pins and pins[0][0]<0:return 6
    firsts=[k for at,k in pins if at<t and k]
    falls=[k for at,k in pins if at<t and not k]
    if len(firsts)>1:return 5
    if 3 in firsts:return 3
    if len(firsts)>len(falls):return 4
    return firsts[0] if firsts else 0
def match_previous(rows):
    items=list(old.cases());saved=old.read(text(old.ROOT/"runs/held.txt"),items)
    for k,base in saved.items():
        cur=rows["prior/"+k]
        # New cases precede the archive. Preserve its press-time face
        # independently from the output aperture trace.
        need(cur["id"]==base["id"]+2*(len(STORIES)+len(WIDTHS)*len(LIMITS)) and
             all(cur["press_face" if n=="face" else n]==v for n,v in base.items() if n!="id"),
             ("changed history",k))
    need(len(saved)==1516,"prior coverage")
def parse(s,items):
    rows=read(s,items);stats=Counter()
    for m,_ in items:
        k=m["key"];z=rows[k];w=m["w"];link=m["link"]
        drive,face,saw=optics_model(m,z)
        need(z["face"]==face and z["saw"]==saw,(k,"path",face,saw,z["face"],z["saw"]))
        c1=optical_code(saw,640);c2=optical_code(saw,960)
        code=c1 if c1==c2 else 7
        body=(8*w if drive else 0)|code
        mail=z["mail"];final=mail[-1]
        got,bad,report,yes,ack,flip=final[7:]
        normal=z["asked"] and not m["halt"] and link not in (2,4,5,6,7,8,9,11)
        expected=(w*9 if link==10 else body)
        need(got==bool(normal) and bad==(link in (4,5,6,7,9,11)),(k,"received",final))
        need(not got or report==expected,(k,"receipt",report,expected))
        need(yes==int(normal and expected==9*w),(k,"recipient",yes,expected))
        need(ack==(got and link!=3),(k,"ack"))
        if z["asked"] and not m["halt"] and link!=8:
            sent=mail[3];need(sent[3] and sent[4]&31==body and sent[4].bit_count()%2,(k,"sender",sent,body))
        got_at=[row[0] for row in mail if row[7]]
        if got:
            start=1100 if link==1 else 1040
            need(got_at==list(range(start,1181,20)),(k,"commit",got_at))
            need(all(row[9]==report and row[10]==yes for row in mail if row[7]),(k,"repeat"))
            need(final[3]==(link==3),(k,"stayed high"))
            copies=[row[6] for row in mail if row[0] in (start-20,start)]
            need(len(copies)==2 and copies[0]^copies[1]==63,(k,"inversion",copies))
        need(all(not row[10] or row[7] and not row[8] for row in mail),"early confirmation")
        stats["trials"]+=1
        if k.startswith("prior/"):
            stats["prior"]+=1
            stats["requests"]+=z["asked"];stats["starts"]+=z["rises"]
            stats["reports"]+=got;stats["matches"]+=yes
            if z["rises"] and not z["lit"]:
                stats["missed"]+=1;stats["recovered"]+=yes
                if m["name"]=="pin":stats["pin_missed"]+=1;stats["pin_recovered"]+=yes
            if z["edges"]==[[0,1 if w==1 else 8],[1,0]]:stats["one"]+=1;stats["one_match"]+=yes
        if "/step/" in k:
            stats["grid"]+=1;stats["grid_matches"]+=yes
            need(yes==(m["at"]>m["d"]),(k,"cutoff"))
    for w in (1,2):
        def z(name):return rows[f"{w}/{name}"]
        def facts(name):return z(name)["mail"][-1][7:11]
        for name in ("one","other","dark","blind","reflection","swapeyes","replayed","whole","later"):
            need(z(name)["asked"] and z(name)["vote"]==560 and z(name)["writes"]==4,"spent")
        need(z("one")["edges"]==z("other")["edges"] and
             [q[0] for q in z("one")["saw"]]==[q[0] for q in z("other")["saw"]] and
             facts("one")[-1] and not facts("other")[-1], "who")
        for a,b in (("one","reflection"),("dark","blind"),("other","swapeyes")):
            need(z(a)["face"]!=z(b)["face"] and z(a)["saw"]==z(b)["saw"] and
                 z(a)["mail"]==z(b)["mail"],(a,b,"observation limit"))
        need(z("one")["mail"][:2]==z("later")["mail"][:2] and facts("one")==facts("later"),"late")
        need(facts("whole")[-1] and not facts("replayed")[-1] and not z("whole")["edges"],"link scope")
    need(stats["missed"]==stats["recovered"]==22 and stats["one"]==stats["one_match"]==16 and
         stats["pin_missed"]==stats["pin_recovered"]==12,"glints")
    match_previous(rows)
    return dict(stats),rows
if __name__=="__main__":run(Path(sys.argv[1]).resolve(),list(cases()))
