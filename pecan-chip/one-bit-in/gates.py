from pathlib import Path
import sys,gzip,json,tempfile,hashlib
D=Path(__file__).resolve().parent/'records'
from simulate import L,run
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    lib=d/'models.v'
    lib.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
    sources=[]
    for n in ['ember','changed']:
        p=d/(n+'.v')
        p.write_bytes(gzip.decompress((D/n/'mapped.v.gz').read_bytes()))
        spec=json.loads((D/n/'size.json').read_text())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==spec['mapped']
        assert spec['sources']['one_bit_in.sv']==hashlib.sha256((L/'one_bit_in.sv').read_bytes()).hexdigest()
        sources.append([lib,p])
    run(sources)
