"""Check the saved scans or run all four circuit tests in separate processes."""
from pathlib import Path
import sys, subprocess

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable Python assertions')
    if sys.argv[1:] not in ([],['--all']):raise SystemExit('Use replay.py [--all]')
    here=Path(__file__).resolve().parent
    checks=['viewer.py','press.py']
    if '--all' in sys.argv:checks+=['capture.py','rtl.py','verify_scan.py','verify_edge.py']
    for command in checks:
        subprocess.run([sys.executable,'-B','-u',command],cwd=here,check=True,timeout=480)
    print('PASS The Telltale Pixel',len(checks),'checks')
