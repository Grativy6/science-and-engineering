"""Join verified traces to the earlier host's exact-slot check.
No source-age or event identifier is added to the caller input.
"""
from histories import *
from dataclasses import replace
sys.path.append(str(OLD))
from boundary import Slot,Controller,Grant

def check():
    pins()
    assert sha(OLD/'boundary.py')=='6567372f54efc0104cf9798ef6718d87593fe9505f8ab53b6f7a15452f54342e'
    saved=json.loads((L/'histories.json').read_text())
    assert saved==build()
    earlier=Slot()
    active=replace(earlier,turn=earlier.turn+1)
    now=Grant('panel',active,73,20)
    old=Grant('panel',earlier,72,20)
    # Grant eligibility is calculated on the trusted side. In each paired
    # run the panel is willing to approve a review, whichever gate is tested.
    def run(index,slot,grant,which,host,review_time=10):
        h=saved[index]
        g=(int(host.check(grant,slot,review_time,False))<<3)|(int(host.check(grant,slot,review_time+1,False))<<4)
        row=Trace(h['title'],h['wave'],h['valid'],h['stop'],g,h['cue'])
        receipt=result(row,which=='local')
        if g==h['grant']:assert receipt==h[which]
        if receipt[1]=='1':host.spend(grant)
        return receipt
    for which in ('prior','local'):
        # Prior ungranted request, then a delayed copy and real local offer
        # as retries of one frozen transaction. Never consume twice.
        host=Controller()
        assert run(0,earlier,None,which,host)=='10'
        assert run(1,active,old,which,host,12)==('10' if which=='prior' else '00')
        assert not host.used
        late=run(1,active,now,which,host,14)
        live=run(2,active,now,which,host,16)
        assert (late,live)==(('11','10') if which=='prior' else ('00','11'))
        assert host.used=={73}
        print(which,'delayed, then live',late,live,'used',len(host.used))
        assert run(10,active,now,which,Controller())==run(2,active,now,which,Controller())=='11'
        for field in vars(active):
            stale=replace(now,slot=replace(active,**{field:None}))
            assert run(2,active,stale,which,Controller())=='10'
        assert run(2,active,replace(now,expires=10),which,Controller())=='10'
        assert run(4,active,now,which,Controller())=='10'
    print('PASS 11 frozen fields per path, expiry, replay, one use, late stop and aligned ambiguity')
if __name__=='__main__':check()
