"""Versioned proposals, frozen enrollment and an independent current-record journal.

A local fixture with synthetic keys. See README.md for the trust assumptions.
"""
from pathlib import Path
import argparse
import base64
import secrets
import sqlite3
from contextlib import closing
from learner import Cinder, ROOT, ORIGIN, encode, CUES
from identity import CAN, RUNNER, VALID, MEDIA, checked, floor, digest, need, name, Ed25519PrivateKey

HERE=Path(__file__).resolve().parent
OLD_RECORD="peaches:stamp:v1:41103da4f1df238860d180517a2f3e93f00260ec28c2bdaa23da693a174341e2"
OLD_KEY="peaches:issuer:v1:4f7b7f8c1809ad506e204c8931e2eb783fb7bc857fb72ceb6116d4f94055560c"
ORIGINAL="6f0c7080cb19994e417cf4e8c7a67f9df36997d0ea8826ee7993d040a5f7f724"
TRAINER="ee3933ca516c15f8c0958e6bbadef2aea88a780f8b9a522ac3dc34874d203957"
RUBRIC=floor.derive_rubric_id("text/markdown",(HERE/"rubric.md").read_bytes().replace(b"\r\n",b"\n"))
ORDER=("","A","B","AA","AB","BA","AAA","ABA","BAA")


def origin():
    previous=floor.strict_json_loads((ORIGIN/"evidence/cards.json").read_bytes())
    stamp=previous["stamps"][OLD_RECORD]
    original=checked(stamp)
    need(stamp["stamp_id"]==OLD_RECORD and stamp["issuer"]["issuer_id"]==OLD_KEY,
         "old measurement pin")
    need(original["kind"]=="pecan.measure/1" and original["path"]=="protected" and
         original["weights"]==digest(ROOT)==ORIGINAL,"starting weights")
    for src,expected in [(HERE/"learner.py",TRAINER),(ORIGIN/"emitter.py",RUNNER)]:
        need(digest(src.read_bytes().replace(b"\r\n",b"\n"))==expected,"implementation")
    need(original["runner"]==RUNNER,"old emitter")
    return original


def root_body():
    return dict(kind="pecan.enroll/1",line="Cinder",reference=OLD_RECORD,
                before=None,after=ORIGINAL,emitter=RUNNER,trainer=TRAINER,
                generation=0,readout=[1,-1,-1],answers="0010",transfer=False)


def sign(key,body):
    unsigned=floor.prepare_unsigned_stamp(public_key=key.public_key().public_bytes_raw(),
        declaration=CAN(body),media_type=MEDIA,claimed_at="2026-12-26T00:00:00Z",
        nonce=secrets.token_bytes(32),rubric_id=RUBRIC)
    return floor.prepare_floor_stamp(unsigned,key.sign(floor.issuer_signature_message(unsigned)))


def body(stamp,issuer):
    need(floor.verify_floor_stamp(stamp)["status"]==VALID,"Floor stamp")
    need(stamp["rubric_id"]==RUBRIC and stamp["issuer"]["issuer_id"]==issuer and
         stamp["declaration"]["media_type"]==MEDIA,"profile or signer")
    data=stamp["declaration"]["bytes"]
    raw=base64.urlsafe_b64decode(data+"="*(-len(data)%4))
    record=floor.strict_json_loads(raw)
    need(CAN(record)==raw,"canonical typed declaration")
    return record


def propose(agent,cue,root,parent,age):
    old=digest(agent.raw)
    agent.learn(cue)
    return dict(kind="pecan.learn/1",line="Cinder",root=root,parent=parent,
                generation=age,emitter=RUNNER,trainer=TRAINER,lesson=cue,target=1,
                before=old,after=digest(agent.raw),readout=agent.model["readout"],
                answers=agent.predict())


def issue():
    origin()
    key=Ed25519PrivateKey.generate()
    records={"":sign(key,root_body())}
    enrollment={"issuer":name(key),"root":records[""]["stamp_id"]}
    def descendants(agent,path):
        for cue in agent.mistakes():
            child=Cinder(agent.raw)
            proposal=propose(child,cue,enrollment["root"],records[path]["stamp_id"],len(path)+1)
            records[path+cue]=sign(key,proposal)
            descendants(child,path+cue)
    descendants(Cinder(),"")
    return enrollment,records


def recompute(old,cue,root,parent,age):
    # Independent of the trainer. For the frozen hidden layer, the two
    # practice vectors have features (0,1) and (1,1). Bias stays -1.
    u,v,b=old
    need(cue in ("A","B") and b==-1,"lesson or bias")
    i=int(cue=="B")
    need(u*i+v<=1,"already correct")
    x,y=u+i,v+1
    vector=[x,y,-1]
    need(x>=1 and y<=2,"protected responses")
    answers="0"+str(int(y>1))+str(int(2*x>1))+str(int(x+y>1))
    def model(ro):
        return encode(dict(hidden=[[2,-1,0],[0,1,0]],readout=ro))
    return dict(kind="pecan.learn/1",line="Cinder",root=root,parent=parent,
                generation=age,trainer=TRAINER,emitter=RUNNER,lesson=cue,target=1,
                before=digest(model(old)),after=digest(model(vector)),
                answers=answers,readout=vector)


def verify_path(pin,stamps):
    need(1<=len(stamps)<=4,"history length")
    records=[body(s,pin["issuer"]) for s in stamps]
    need(stamps[0]["stamp_id"]==pin["root"] and CAN(records[0])==CAN(root_body()),"root")
    for age,r in enumerate(records[1:],1):
        expected=recompute(records[age-1]["readout"],r["lesson"],pin["root"],
                           stamps[age-1]["stamp_id"],age)
        need(CAN(r)==CAN(expected),"wrong parent or update")
    return records[-1]


def validate(pin,stamps):
    origin()
    need(set(stamps)==set(ORDER),"incomplete fixture")
    out={}
    for path in ORDER:
        chain=[stamps[path[:k]] for k in range(len(path)+1)]
        record=verify_path(pin,chain)
        if path: need(record["lesson"]==path[-1],"fixture name")
        out[path]=record
    return out


def load(folder=HERE/"evidence"):
    return tuple(floor.strict_json_loads((folder/f).read_bytes()) for f in ("enrollment.json","steps.json"))


class Journal:
    """Only a trusted single owner of this DB can settle 'current'.

    A row carries an immutable head identifier, its generation, and the
    allowance for this single lamp. All writers share one compare-and-set.
    """
    def __init__(self,path,pin,steps):
        self.pin=dict(pin)
        self.steps=floor.strict_json_loads(CAN(steps))
        self.versions=validate(self.pin,self.steps)
        self.db=sqlite3.connect(path,timeout=3,isolation_level=None)
        self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("CREATE TABLE IF NOT EXISTS chosen (id INTEGER PRIMARY KEY CHECK(id=1), "
                        "root TEXT NOT NULL, head TEXT NOT NULL, age INTEGER NOT NULL,"
                        "permit INTEGER NOT NULL CHECK(permit IN (0,1,2)))")
        self.db.execute("INSERT OR IGNORE INTO chosen VALUES (1,?,?,0,0)",(pin["root"],pin["root"]))
        self.state()

    def close(self):
        self.db.close()

    def state(self):
        r,tip,age,permit=self.db.execute("SELECT root,head,age,permit FROM chosen WHERE id=1").fetchone()
        need(r==self.pin["root"],"wrong journal")
        matches=[p for p,s in self.steps.items() if s["stamp_id"]==tip and len(p)==age]
        need(len(matches)==1,"unrecognized current head")
        return matches[0],permit

    def adopt(self,path):
        need(path in self.steps and path!="","unknown step")
        chain=[self.steps[path[:i]] for i in range(len(path)+1)]
        r=verify_path(self.pin,chain)
        cur=self.db.execute("UPDATE chosen SET head=?,age=age+1,permit=0 "
             "WHERE id=1 AND root=? AND head=? AND age=?",
             (chain[-1]["stamp_id"],r["root"],r["parent"],len(path)-1))
        return cur.rowcount==1

    def panel(self,path):
        # External human action in this fixture, never called by the learner.
        return self._permission(path,0,1)

    def claim(self,path):
        return self._permission(path,1,2)

    def _permission(self,path,old,new):
        cur=self.db.execute("UPDATE chosen SET permit=? WHERE id=1 AND root=? AND head=? AND permit=?",
                 (new,self.pin["root"],self.steps[path]["stamp_id"],old))
        return cur.rowcount==1


def train(db,pin,steps):
    with closing(Journal(db,pin,steps)) as journal:
        path,_=journal.state()
        agent=Cinder()
        for cue in path:
            agent.learn(cue)
        print("Loaded",path or "original",agent.model["readout"],agent.predict())
        while (cue:=agent.choose()) is not None:
            agent.learn(cue)
            path+=cue
            need(digest(agent.raw)==journal.versions[path]["after"],"actual learned bytes")
            need(journal.adopt(path),"another writer advanced first")
            print("Learned",path,agent.model["readout"],agent.predict(),"permit",journal.state()[1])
        return path


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    cmd=parser.add_mutually_exclusive_group(required=True)
    cmd.add_argument("--enroll",type=Path,help="create a fresh, separate synthetic enrollment")
    cmd.add_argument("--learn",type=Path,help="use one private laboratory journal")
    cmd.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.enroll:
        pins,records=issue()
        validate(pins,records)
        args.enroll.mkdir(exist_ok=False)
        for f,v in (("enrollment.json",pins),("steps.json",records)):
            (args.enroll/f).write_bytes(CAN(v)+b"\n")
    elif args.learn:
        train(args.learn,*load())
    else:
        checked_rows=validate(*load())
        for k,r in checked_rows.items():
            print(k or "root",r["readout"],r["answers"],r["after"][:14])
