"""Read two fixed masks or two different simulated UID parts on exactly the same gate netlist."""
NAMES={'amber':'c45a97d0d3a6b17f83cf009ce4b92776','blue':'445a97d0d3a6b17f83cf009ce4b92776'}
from view import A,F,L,sys,gzip,json
from pathlib import Path
from live import execute
from tempfile import TemporaryDirectory
def test(layout=A):
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'models.v').write_bytes(gzip.decompress((F/'replay/models.v.gz').read_bytes()))
        for name in ['amber','blue','companion']:
            (d/'gates.v').write_bytes(gzip.decompress((layout/name/'final.v.gz').read_bytes()))
            top='mask_tb' if name in NAMES else 'bus_tb'
            expected=None
            for kind,files in [('source',[L/name/'project.sv']),('routed',['models.v','gates.v'])]:
                execute(['iverilog','-g2012','-s',top,'-o','sim',*files,L/(top+'.sv')],d,'build.log')
                args=['+id='+NAMES[name]] if name in NAMES else []
                parts=execute(['vvp','sim',*args],d,'test.log').splitlines()
                out=[l for l in parts if l.startswith(('BUS ','TAG ','PASS '))]
                if expected is not None:assert out==expected
                expected=out
                assert out[-1].startswith('PASS')
                print(name,kind,out[-1],flush=True)
            print(*expected[:-1],sep='\n')
if __name__=='__main__':test(A/'matched' if '--matched' in sys.argv else A)
