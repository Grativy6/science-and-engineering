"""The old and new paths each receive one software sample per turn."""
from histories import *
from tempfile import TemporaryDirectory
import subprocess as sp

def run(netlists=None):
    pins()
    rows=build();assert rows==json.loads((L/'histories.json').read_bytes())
    with TemporaryDirectory() as td:
        d=Path(td)
        (d/'cases.txt').write_text(fixture(rows))
        for swap in (0,1):
            flags=['-DSWAP'] if swap else []
            if netlists:
                flags+=['-DCELLS'];src=netlists[swap]
            else:src=[L/'made_this_turn.sv',OLD/'one_bit_in.sv']
            sp.run(['iverilog','-g2012','-s','slots','-o','sim',*flags,*src,L/'test/slots.sv'],cwd=d,check=True)
            p=sp.run(['vvp','sim'],cwd=d,capture_output=True,text=True,timeout=400)
            if p.returncode:raise RuntimeError((p.stdout+p.stderr)[-810:])
            echoes=[s for s in p.stdout.splitlines() if s.startswith('ECHO ')]
            assert echoes==[f'ECHO {n} {int(bool(n&32))}' for n in range(1024)]
            for bound in range(11):
                success=sum(int(e.split()[-1]) for e in echoes[:1<<bound])
                assert success==(0 if bound<6 else 1<<(bound-1))
            print('PASS 1024 echo schedules, first replay at delay 6',flush=True)
            lines=[x for x in p.stdout.splitlines() if x.startswith(('GRID','PRIOR','CASE','PASS'))]
            assert len([x for x in lines if x.startswith(('GRID','PASS'))])==3
            if not swap:
                assert [x for x in lines if x.startswith('CASE')]==[f"CASE {i} {t['prior']} {t['local']}" for i,t in enumerate(rows)]
            print('\n'.join(lines),flush=True)
if __name__=='__main__':run()
