"""The saved trace needs only Python. Live replay also needs A0BK and Icarus."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,json,os,subprocess as sp,sys
L=Path(__file__).resolve().parent
def modules():
    paths=[]
    for line in (L/'rtl.sha256').read_text().splitlines():
        sha,n=line.split()
        d=L/'rtl' if (L/'rtl').is_dir() else (L.parents[1]/'ember-core' if n=='math_unit.sv' else L.parent/'at-retirement')
        path=d/n
        assert hashlib.sha256(path.read_bytes()).hexdigest()==sha,n
        paths.append(path)
    return paths

def check():
    if not __debug__:raise RuntimeError('Use Python with assertions on')
    modules()
    raw=(L/'observed.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='c415223d4db34a2d585b2ca33c6e20274e4df73f53207d3926f7b73ae3e2133d'
    r=json.loads(raw);h=r['history']
    assert len(h)==20 and len({t['lineage']['occurrence'] for t in h})==20
    assert all(t['request']==1 and t['retired']==1 and t['lineage']['execution_authority']=='NONE' for t in h)
    assert all(t['bits']=='00' for t in h if t['lineage']['active'])
    assert [t['turn'] for t in h if t['decision']['explicit_no']]==[3,18]
    assert [t['turn'] for t in h if t['bits']=='11']==[16]
    assert h[3]['lineage']['prior_refusal']==r['denials'][0]
    assert h[-1]['lineage']['prior_refusal']==r['denials'][1]
    assert r['tip']==h[-1]['receipt']
    if (L/'panel.in').is_file():
        from viewer import page
        assert page()==(L/'Still-No.html').read_bytes()
    print('PASS saved trace, 20 occurrences, both refusal chains and unchanged RTL',flush=True)

def replay():
    # Windows hosts may point PECAN_WSL_TOOLS at the existing Linux tool root
    # containing usr/bin and usr/lib. Native systems use their normal PATH.
    wsl=os.environ.get('PECAN_WSL_TOOLS')
    def cmd(name):
        if wsl:return ['wsl.exe','--exec','env','LD_LIBRARY_PATH='+wsl+'/usr/lib/x86_64-linux-gnu',wsl+'/usr/bin/'+name]
        return [name]
    def local(p):
        if not wsl:return str(p)
        return sp.check_output(['wsl.exe','--exec','wslpath','-a',Path(p).resolve().as_posix()],text=True).strip()
    with TemporaryDirectory() as td:
        sim=local(Path(td)/'lamp')
        sp.run([*cmd('iverilog'),'-g2012','-s','lamp','-o',sim,*map(local,modules()),local(L/'lamp.sv')],check=True,timeout=90)
        sp.run([sys.executable,'-B',L/'demo.py','--',*cmd('vvp'),'-i',sim],cwd=L,check=True,timeout=150)

if __name__=='__main__':
    check()
    if sys.argv[1:] not in ([],['--host'],['--live'],['--all']):raise ValueError('Use --host, --live or --all')
    if sys.argv[1:]==['--all']:
        sp.run([sys.executable,'-B',L/'clocked.py'],cwd=L,check=True,timeout=180)
        sp.run([sys.executable,'-B',L/'formal.py'],cwd=L,check=True,timeout=180)
    if sys.argv[1:] in (['--host'],['--live']):
        sp.run([sys.executable,'-B',L/'verify.py'],cwd=L,check=True,timeout=160)
    if '--live' in sys.argv:
        replay()
        print('PASS live CPU, A0BK, PECAN and exact receipt replay')
