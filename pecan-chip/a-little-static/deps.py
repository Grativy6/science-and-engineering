"""Pin the earlier link. Only the delivery sampler and tests live here."""
from pathlib import Path
import hashlib,sys
L=Path(__file__).resolve().parent
kit=L/'baseline'
def dir_for(k):return kit if kit.is_dir() else L.parent/k
OLD=dir_for('every-handoff')
FIVE=dir_for('all-five')
FAR=dir_for('the-far-end')
sys.path.insert(0,str(OLD))
from codebook import T,ROWAN,ALDER,encode,read,pack,imitate
ELM=imitate(T,[24])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def refs():return [OLD/'next_mark.sv',OLD/'receiver.sv',FIVE/'all_five.sv',FAR/'far_end.sv']
def inputs():return refs()+[L/'spacing.sv']
def originals():return refs()+[OLD/'codebook.py']
def pins():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    assert [s.split() for s in (L/'baseline.sha256').read_text().splitlines()]==[[sha(f),f.name] for f in originals()]
