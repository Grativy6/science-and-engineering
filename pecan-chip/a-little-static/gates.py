"""Re-run the tested cell netlists using the previously pinned cell models."""
from pathlib import Path
import sys,gzip,tempfile
D=Path(__file__).resolve().parent/'records'
from simulate import *
def gates():
    pins()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        models=d/'models.v'
        models.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
        files={x.name:x for x in inputs()}
        def net(n):
            p=d/(n+'.v')
            p.write_bytes(gzip.decompress((D/n/'mapped.v.gz').read_bytes()))
            r=json.loads((D/n/'size.json').read_bytes())
            assert sha(p)==r['mapped']
            for k,h in r['sources'].items():assert sha(files[k])==h
            return p
        run([models,net('far_reader'),net('step7'),net('step11')])
if __name__=='__main__':gates()
