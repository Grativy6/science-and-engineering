"""Replay from saved gate netlists, using the older standalone switch and reader."""
from pathlib import Path
import sys,gzip,json,tempfile
D=Path(__file__).resolve().parent/'records'
from simulate import *
def gates():
    with TemporaryDirectory() as td:
        d=Path(td);models=d/'models.v'
        models.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
        old=FIVE/'records'
        def net(n,root=D):
            p=d/(n+'.v')
            p.write_bytes(gzip.decompress((root/n/'mapped.v.gz').read_bytes()))
            r=json.loads((root/n/'size.json').read_bytes())
            assert sha(p)==r['mapped']
            for k,h in r['sources'].items():
                if k=='all_five.sv':src=FIVE
                elif k in ('receiver.sv','next_mark.sv'):src=BASE
                else:src=L
                assert sha(src/k)==h
            return p
        src=[models,net('five_join',old),net('every_reader',old),net('echo_reader'),net('far_reader'),net('pilot_reader'),net('pilot_launch')]
        check(True,src)
if __name__=='__main__':gates()
