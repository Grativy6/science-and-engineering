"""Trusted local directory and a persistent four-seat reader, all synthetic."""
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from backplane import CAN,digest,load,verify,route,need
from reader import unpack,plan,ASK,PAIR,REMOVE,RENEW,OWNERS

# Public toy notes, one per member. No message carries any actual notebook.
PAGES=(2,7,3,9)


class Desk:
    """One independent owner. Reopening never initializes missing state."""
    def __init__(self,path,pins,create=False):
        self.pins=pins
        path=Path(path).resolve()
        if create:
            with path.open("xb"):pass
        self.db=sqlite3.connect(path.as_uri()+"?mode=rw",uri=True,isolation_level=None)
        self.db.execute("PRAGMA synchronous=FULL")
        if create:
            self.db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE home(seat INTEGER PRIMARY KEY, address TEXT UNIQUE,
                owner TEXT, enrollment TEXT, word INTEGER, profile TEXT, page INTEGER);
            """)
            for i in range(4):
                self.db.execute("INSERT INTO home VALUES(?,?,?,?,?,?,?)",
                    (i,route(i),OWNERS[i],digest(CAN(pins)),0,pins["roster"][i][0]["model"],PAGES[i]))
            self.db.commit()
        rows=self.db.execute("SELECT seat, address, owner, enrollment FROM home ORDER BY seat").fetchall()
        need(rows==[(i,route(i),OWNERS[i],digest(CAN(pins))) for i in range(4)],"provisioning")

    def close(self):
        self.db.close()

    def word(self,seat):
        return unpack(self.db.execute("SELECT word FROM home WHERE seat=?",(seat,)).fetchone()[0])

    def bookmark(self,seat,panel_owner):
        # The panel approves this read independently of the lamp grants.
        w=self.word(seat)
        addr,owner,profile,page=self.db.execute(
            "SELECT address,owner,profile,page FROM home WHERE seat=?",(seat,)).fetchone()
        if not w.valid() or not w.slot or panel_owner!=owner:return None
        slot=self.pins["roster"][seat][w.slot-1]
        if slot["model"]!=profile:return None
        return addr,page

    def act(self,seat,op,lamp=0,slot=0,packet=None,cut="complete"):
        need(cut in ("old","new","complete"),"power model")
        # Admin commands are supplied by the local panel fixture only.
        tag=verify(packet,self.pins) if op==ASK else None
        self.db.execute("BEGIN IMMEDIATE")
        try:
            old=self.word(seat)
            new,will_start=plan(seat,old,op,lamp,slot,tag)
            if new!=old:
                self.db.execute("UPDATE home SET word=? WHERE seat=?",(new.code(),seat))
            if cut=="old":
                self.db.rollback()
                return False
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        return will_start and cut=="complete"


def exercise():
    pins,mail=load()
    old=mail["River amber G1"]
    new=mail["River amber G2"]
    spare=mail["River amber binding 2"]
    reinsert=mail["River amber binding 3"]
    with TemporaryDirectory(prefix="family-seats-") as temp:
        path=Path(temp)/"practice.db"
        with closing(Desk(path,pins,True)) as d:
            for seat in range(4):
                d.act(seat,PAIR,slot=1)
                d.act(seat,RENEW)
                d.act(seat,RENEW,lamp=1)
            before=[d.word(i) for i in range(4)]
            need(d.bookmark(1,"River")==("H1/seat-2",7),"home")
            d.act(1,RENEW,cut="old")
            need(d.word(1)==before[1],"not yet renewed")
            d.act(1,RENEW,cut="new")
        with closing(Desk(path,pins)) as d,closing(Desk(path,pins)) as peer:
            need(not d.act(1,ASK,packet=old),"outstanding G1")
            need(d.act(1,ASK,packet=new) and not peer.act(1,ASK,packet=new),"two readers")
            need(d.word(1).blue==1,"other lamp")
            d.act(1,REMOVE)
            need(d.bookmark(1,"River") is None,"unplug")
            d.act(1,PAIR,slot=2)
            need(d.bookmark(1,None) is None and d.bookmark(1,"Lee") is None,"private")
            need(d.bookmark(1,"River")==("H1/seat-2",7) and d.word(1).amber==0,"resume")
            need(not d.act(1,ASK,packet=spare),"ungranted replacement")
            d.act(1,RENEW)
            need(not d.act(1,ASK,packet=old),"first module")
            need(not d.act(1,ASK,packet=spare,cut="new"),"committed before light")
        with closing(Desk(path,pins)) as d:
            need(not d.act(1,ASK,packet=spare),"no retry after spend")
            d.act(1,PAIR,slot=1)
            d.act(1,RENEW)
            need(not d.act(1,ASK,packet=old) and d.act(1,ASK,packet=reinsert),"reinserted key")
            d.act(1,PAIR,slot=3)
            need(d.bookmark(1,"River") is None,"different AI")
            d.act(1,RENEW)
            need(d.act(1,ASK,packet=mail["River amber binding 4"]),"new AI on own permission")
            need(all(d.word(i)==before[i] for i in (0,2,3)),"neighbor")
    print("PASS persistent reader: two handles, three stages, stale mail, consent, reinsert, replacement and neighbors.")


if __name__=="__main__":
    exercise()
