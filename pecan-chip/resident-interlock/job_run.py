"""Check the alias and original grant independently of the compiled sensor."""
from job_root import setup,HERE,NAMES,need,pins,save,execute
from hold_run import retired
from pathlib import Path
from collections import Counter
import tempfile,sys
def stops(mode,j,c,h):
    if mode==2:return bool(c)
    return bool(c & (1 if mode==3 else h if mode==4 else j))
def score(log,mode):
    counts=Counter();keys=set();stories={};done=False
    for line in log.splitlines():
        tok=line.split()
        if not tok or tok[0] not in ("test","begin","row","end","PASS"):continue
        z=list(map(int,tok[1:]))
        if tok[0]=="test":
            i,j,at,c,g,h,was,left,y,w,r,q=z
            key=tuple(z[:6])
            need(0<=i<6 and j in (1,2) and 1<=at<=9 and 0<=c<4 and 0<=g<3 and 0<=h<4 and key not in keys,key)
            keys.add(key)
            gone=stops(mode,j,c,h)
            should=stops(0,j,c,h)
            need(was==j and left==(0 if gone else j),("map",mode,z))
            need(y==w==(not gone or at>6) and r==((not gone or at==9)<<i),("grant",mode,z,gone))
            need(q==(retired(i) if y else 0x1401),("word",z))
            counts["cases"]+=1;counts["starts"]+=int(bool(r))
            counts["extra"]+=int(bool(r) and should and at<9)
            counts["lost"]+=int(not r and not should)
            counts["silent_spend"]+=int(w and not r)
            if c==3-j and at<9:counts["meal_survived"]+=int(bool(r))
        elif tok[0]=="begin":
            i,j,story,slot=z;rows=[]
        elif tok[0]=="row":
            need(len(z)==24 and z[0]==len(rows)-(5 if story in (7,8,9,14) else 0),z)
            need(z[21]==(113 if z[20] else 42),z)
            rows.append(z)
        elif tok[0]=="end":
            sid,y,w,r,q,binds=z
            stem=f"{i}/{j}/{story}"
            need(stem not in stories and sid==story and len(rows) in (11,16) and rows[-1][0]==10,stem)
            need([sum(row[k] for row in rows) for k in (15,17,18)]==[y,w,r] and
                 q==(retired(i) if y else 0x1401),stem)
            if story in (1,2,3,11,12,13):
                c={1:1,2:2,11:j,13:j}.get(story,0)
                allow=not stops(mode,j,c,3-j)
                fire=allow
                vote=allow or story==13
            elif story in (4,5,6,10,15):vote=fire=story==4 and mode==1 or story==5 and mode==5
            elif story in (7,8,9,14):
                vote=fire=story==9 or story==7 and mode==5 or mode==3 and j==2
            else:raise ValueError(story)
            need(y==w==vote and r==int(fire)<<i,(mode,stem,z,vote,fire))
            if story==4:need(binds==0 and (rows[0][9]==2 if mode==1 else rows[0][9]==0),stem)
            if mode==0 and story in (8,9):need(rows[-10][7]==3-j,"fresh mapping")
            stories[stem]=dict(slot=slot,rows=rows,vote=y,write=w,effect=r,journal=q)
        else:
            need(z==[mode,5184] and not done,"total");done=True
    need(len(keys)==5184 and len(stories)==180 and done,NAMES[mode])
    return dict(counts=dict(counts),stories=stories)
def main(out):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="named-job-") as wd:
        d=Path(wd);files=setup(d,[HERE/"job_test.sv"])+["job_test.sv"]
        record={}
        for mode,name in enumerate(NAMES):
            execute(d,"iverilog","-g2012","-s","job_test",f"-Pjob_test.MODE={mode}","-o","sim",*files)
            s=execute(d,"vvp","sim",timeout=64)
            (out/(name+".txt")).write_text(s)
            record[name]=z=score(s,mode)
            print(name,z["counts"],flush=True)
        save(out/"trials.json",dict(inputs=pins(d,files),data=record))
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
