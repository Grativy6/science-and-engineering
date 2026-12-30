"""Check saved frames without a key or run the processor in a temporary build."""
from derive import *
from viewer import page
import tempfile,json,subprocess as sp,shutil

def check():
    pins()
    assert cpu()==(L/'display_cpu.sv').read_text()
    assert sha(L/'review.bin')=='fb585fbb25736960c9673f77b3b8f3f3ae3cd994ea1ff167f372daef4ce7ad00'
    e=json.loads((L/'evidence.json').read_bytes())
    traces=e['traces']
    assert len(traces)==32 and len(e['frames'])==3
    assert [r['mode'] for r in traces if r['review']]==[0,14,25,26]
    assert [sum(r[k] for r in traces) for k in ('frame','key','verified')]==[25,18,8]
    assert all(not r['review'] or (r['verified'] and r['key'] and r['frame']) for r in traces)
    assert (L/'Before-the-Tap.html').read_bytes()==page()
    print('PASS 32 board traces, 3 bitmaps, pinned earlier design, viewer and ROM',flush=True)

def full():
    with tempfile.TemporaryDirectory(prefix='pecan-display-') as td:
        d=Path(td)
        p=sp.run(['bash',L/'build.sh',d],cwd=L,text=True,capture_output=True,timeout=240)
        if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-1000:])
        sp.run([sys.executable,'-B',L/'test_board.py',d],cwd=L,check=True,timeout=420)
        sp.run([sys.executable,'-B',L/'order.py'],cwd=L,check=True,timeout=180)
if __name__=='__main__':
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all for a fresh run')
    check()
    if '--all' in sys.argv:full()
