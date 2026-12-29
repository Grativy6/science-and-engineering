from pathlib import Path
import sys,json,gzip,tempfile
D=Path(__file__).resolve().parent/'records'
from simulate import *
with tempfile.TemporaryDirectory() as td:
    d=Path(td);lib=d/'lib.v'
    lib.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
    def net(n):
        p=d/(n+'.v')
        p.write_bytes(gzip.decompress((D/n/'mapped.v.gz').read_bytes()))
        info=json.loads((D/n/'size.json').read_bytes())
        assert sha(p)==info['mapped']
        for k,h in info['sources'].items():assert sha((OLD if n=='old' else L)/k)==h
        return p
    run([[lib,net('old'),net('slot')],[lib,net('swap')]])
