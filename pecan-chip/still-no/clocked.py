"""Public hardware replay with recorded host controls. No kernel install needed."""
from replay import L,check,modules
import gzip,json,subprocess as sp,tempfile,sys,hashlib
from pathlib import Path

def run(gates=False):
    check()
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)
        src=modules()
        if gates:
            lib=p/'models.v';unit=p/'unit.v'
            lib.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
            records=L.parent/'at-retirement/records/ember_pecan'
            unit.write_bytes(gzip.decompress((records/'mapped.v.gz').read_bytes()))
            assert hashlib.sha256(unit.read_bytes()).hexdigest()==json.loads((records/'size.json').read_bytes())['mapped']
            src=[lib,unit]
        sp.run(['iverilog','-g2012','-s','lamp','-o','sim',*src,L/'lamp.sv'],cwd=p,timeout=120,check=True)
        data=json.loads((L/'observed.json').read_bytes())['history']
        tag=data[0]['model']
        commands=[];want=['BOOT '+tag]
        for x in data:
            n=x['turn']
            if n==12:
                commands.append('2');want.append('BOOT '+tag)
            controls=' '.join(str(x[k]) for k in ('approval_signal','final_current','veto'))
            commands.extend(['1',str(int(x['lineage']['slot_current'])),controls])
            want.extend([f"CAPTURE {n} 1 1",f"REVIEW {n} {x['review']}",f"RESULT {n} {x['bits']}"])
        r=sp.run(['vvp','-i','sim'],cwd=p,input='\n'.join(commands+['0','']),text=True,capture_output=True,timeout=120)
        if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-420:])
        got=[s for s in r.stdout.splitlines() if s.startswith(('BOOT','CAPTURE','REVIEW','RESULT'))]
        assert len(data)==20 and got==want
        print('PASS 20 mapped histories' if gates else 'PASS 20 source histories')
if __name__=='__main__':run('--gates' in sys.argv)
