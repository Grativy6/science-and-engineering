"""Check all earlier samples, not just the status-byte masks, on each layout."""
from view import A,F,L,sys,gzip,json
from pathlib import Path
from live import execute
import hashlib,tempfile
def compare(layout=A):
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        tb=(L.parent/'room-for-ember/test/tile_tb.sv').read_text().replace('tt_um_pecan_ember chip','tt_um_pecan_badge chip')
        (d/'test.sv').write_text(tb)
        (d/'models.v').write_bytes(gzip.decompress((F/'replay/models.v.gz').read_bytes()))
        for name in ['amber','blue','companion']:
            (d/'gates.v').write_bytes(gzip.decompress((layout/name/'final.v.gz').read_bytes()))
            for kind,src in [('source',[L/name/'project.sv']),('routed',['models.v','gates.v'])]:
                execute(['iverilog','-g2012','-s','tile_tb','-o','sim',*src,'test.sv'],d,'compile')
                for label in ('pins','stories'):
                    data=((L.parent/'room-for-ember/test/stimulus.txt').read_bytes() if label=='pins' else gzip.decompress((F/'replay/scenes.txt.gz').read_bytes()))
                    (d/'stimulus.txt').write_bytes(data)
                    old=gzip.decompress((F/'replay'/(label+'.log.gz')).read_bytes()).decode()
                    s=execute(['vvp','sim'],d,'result.log')
                    trace=lambda x:[l for l in x.splitlines() if l.startswith('pins ')]
                    pins=trace(s);expect=trace(old)
                    assert pins==expect,next((p,q) for p,q in zip(pins,expect) if p!=q)
                    assert len(pins)==len(data.splitlines())
                    print("PASS",name,kind,label,len(pins),hashlib.sha256('\n'.join(pins).encode()).hexdigest(),flush=True)
if __name__=='__main__':compare(A/'matched' if '--matched' in sys.argv else A)
