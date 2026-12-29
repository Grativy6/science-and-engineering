"""Replay from the saved evidence only. Use --all with Icarus and vvp for live compilations."""
from page import *
import subprocess,tempfile
def run():
    if not __debug__:raise RuntimeError('keep checks on')
    assert page()==(L/'Room-for-Ember.html').read_bytes()
    for f in ('good/check.log.gz','negative/check.log.gz','veto/proof.log.gz'):
        text=packed(A/'proof'/f)
        assert (b'model found: FAIL!' if f.startswith('negative') else b'no model found: SUCCESS!') in text
        if f.startswith('good'):assert text.count(b'SAT solving finished - model found:')==3
    for f in ['matched','route']:
        q=A/f
        assert not (q/'antennas.rpt').stat().st_size and not (q/'drc.rpt').stat().st_size
        for n in ['route.log','readback.log']:
            s=(q/n).read_text(encoding='utf8')
            assert 'CONNECTED 1' in s and 'VIOLATED' not in s
    print('PASS three layouts in viewer, saved timing, formal and control logs')
    live=sys.argv[1:]==['--all']
    if not live and sys.argv[1:]:raise ValueError('use --all or no options')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'tb.sv').write_bytes((L/'test/tile_tb.sv').read_bytes())
        (d/'cells.v').write_bytes(packed(A/'replay/models.v.gz'))
        for f in ['pins','stories']:
            r=record(f);bench=A/'replay'
            traffic=(L/'test/stimulus.txt').read_bytes() if f=='pins' else packed(bench/'scenes.txt.gz')
            (d/'stimulus.txt').write_bytes(traffic)
            builds=[('project',L/'src/project.sv',r['runs']['project'])]
            if f=='pins':
                builds+=[('mapped',A/'route/mapped.v.gz',r['runs']['mapped']),
                         ('spaced',A/'route/final.v.gz',r['runs']['final'])]
            builds.append(('matched',A/'matched/final.v.gz',(record('pinmatch') if f=='pins' else r)['runs']['final']))
            expected=[l for l in packed(bench/(f+'.log.gz')).decode().splitlines() if l.startswith('pins ')]
            trace=sha256('\n'.join(expected).encode()).hexdigest()
            assert len(expected)==r['counts']['ticks']
            for cmd,result in zip(traffic.decode().splitlines(),expected,strict=True):
                i,t,_,_,_,_,mask,w=cmd.split()
                _,k,j,got=result.split()
                assert i==k and j==t and int(got,16)&int(mask,16)==int(w,16)
            for name,p,m in builds:
                s=packed(p) if p.suffix=='.gz' else p.read_bytes()
                assert sha256(s).hexdigest()==m['src'] and trace==m['trace']
                if live:
                    (d/'unit.sv').write_bytes(s)
                    extra=['cells.v'] if p.suffix=='.gz' else []
                    subprocess.run(['iverilog','-g2012','-s','tile_tb','-o','sim',*extra,'unit.sv','tb.sv'],cwd=d,timeout=70,check=True)
                    out=subprocess.run(['vvp','sim'],cwd=d,capture_output=True,text=True,timeout=150,check=True).stdout.splitlines()
                    assert [l for l in out if l.startswith('pins ')]==expected
                    assert f"PASS {r['counts']['ticks']} cycles {r['counts']['full']} full-byte checks" in out
            print("PASS",f,len(r['names']),'cases',len(expected),'cycles',len(builds),'builds','fresh simulation' if live else 'saved traces')
if __name__=='__main__':run()
