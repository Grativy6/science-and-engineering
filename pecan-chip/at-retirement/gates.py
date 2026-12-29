"""Repeat the 26 synthetic programs on the mapped integrated circuit."""
from simulate import suite
from assemble import L,sha,sources
from pathlib import Path
import tempfile,gzip,json
def replay():
    root=L/'records/ember_pecan'
    meta=json.loads((root/'size.json').read_bytes())
    assert meta['sources']=={f.name:sha(f) for f in sources()}
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)
        lib,unit=d/'models.v',d/'unit.v'
        lib.write_bytes(gzip.decompress((L.parent/'room-for-ember/records/replay/models.v.gz').read_bytes()))
        unit.write_bytes(gzip.decompress((root/'mapped.v.gz').read_bytes()))
        assert sha(unit)==meta['mapped']
        suite(net=[lib,unit])
if __name__=='__main__':replay()
