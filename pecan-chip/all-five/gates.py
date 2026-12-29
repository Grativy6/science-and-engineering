"""Replay the actual mapped logic with the previously pinned digital cell models."""
from pathlib import Path
import sys,gzip,json,tempfile,hashlib
L=Path(__file__).resolve().parent
A=L/'records'
sys.path.insert(0,str(L))
from simulate import test
from trials import inventory,wire,sha,OLD
def gates():
    prior=OLD/'records'
    assert [f'{wire(s):032x}' for s in inventory()]==json.loads((prior/'saved/tall.json').read_text())[:170]
    print('PASS 170 valid transmitter words match previous gate readback',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'models.v').write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
        def net(n):
            p=d/(n+'.v')
            p.write_bytes(gzip.decompress((A/n/'mapped.v.gz').read_bytes()))
            r=json.loads((A/n/'size.json').read_bytes())
            assert sha(p)==r['mapped']
            for k,h in r['sources'].items():
                assert sha((L if k=='all_five.sv' else OLD)/k)==h
            return [d/'models.v',p]
        from compare import comparison
        join=net('five_join');full=net('all_five');desk=net('every_reader')
        test(join,full)
        assert comparison([*full,join[1],desk[1]])==json.loads((L/'comparison.json').read_text())
if __name__=='__main__':gates()
