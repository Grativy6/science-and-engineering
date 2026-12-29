from pathlib import Path
import subprocess as sp, tempfile
L=Path(__file__).resolve().parent

def run(sources=None):
    with tempfile.TemporaryDirectory() as td:
        for index,program in enumerate((0x24,0x21)):
            args=['iverilog','-g2012','-s','test','-o','check']
            if index:args+=['-DCHANGE']
            args+=['-DGATES',*sources[index]] if sources else [L/'one_bit_in.sv']
            sp.run([*args,L/'test.sv'],cwd=td,check=True)
            r=sp.run(['vvp','check'],cwd=td,text=True,capture_output=True,timeout=100)
            if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-460:])
            logs=[s for s in r.stdout.splitlines() if s.startswith('PASS')]
            assert len(logs)==2
            wanted=(b'PECAN-EMBER-1'+bytes((0xe1,0x31,program))).hex()
            assert logs[0]==f'PASS {wanted} slots 32897 routed 512 spends 8'
            print(*logs,sep='\n',flush=True)
            from boundary import cases,fixture
            rows=[item for item in cases() if item['image']==program]
            (Path(td)/'cases.txt').write_text(fixture(rows))
            args[args.index('test')]='test_host'
            sp.run([*args,L/'test_host.sv'],cwd=td,check=True)
            r=sp.run(['vvp','check'],cwd=td,text=True,capture_output=True,timeout=45)
            if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-450:])
            assert [l for l in r.stdout.splitlines() if l.startswith('HOST ')]==['HOST '+x['tag']+' '+x['software_reply'] for x in rows]
            print('PASS',len(rows),'host traces, tags and reports',flush=True)
if __name__=='__main__':run()
