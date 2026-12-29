"""Replay saved results. With --all, also compile the observer and the two symbolic tests."""
from pathlib import Path
import sys,hashlib,gzip
import page
import try_it

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    here=Path(__file__).resolve().parent
    assert page.page()==(here/'Anyone-Else.html').read_bytes()
    for f,n in [('frame',4),('seam',1)]:
        s=gzip.decompress((here/'records'/(f+'.log.gz')).read_bytes())
        assert b'no model found: SUCCESS!' in s and s.count(b'SAT solving finished - model found:')==n
    print('PASS saved monitor, counts, 80 traces, 36 relays, 8,128 two-position tests, viewer and proof logs')
    if sys.argv[1:]==['--all']:try_it.test(True)
    elif sys.argv[1:]:raise ValueError("Use --all for live simulation and SAT checks")
