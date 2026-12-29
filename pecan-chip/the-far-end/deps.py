"""Use the earlier published sources or their exact copies from the portable kit."""
from pathlib import Path
import hashlib,sys
L=Path(__file__).resolve().parent
kit=L/'baseline'
BASE=kit if kit.is_dir() else L.parent/'every-handoff'
FIVE=kit if kit.is_dir() else L.parent/'all-five'
sys.path.insert(0,str(BASE))
from codebook import A,B,T,ROWAN,ALDER,encode,read,imitate,pack
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def sources():return [BASE/'next_mark.sv',BASE/'receiver.sv',FIVE/'all_five.sv',L/'far_end.sv']
def pins():
    if not __debug__:raise RuntimeError("Enable Python assertions")
    old=[*sources()[:-1],BASE/'codebook.py']
    assert [s.split() for s in (L/'baseline.sha256').read_text().splitlines()]==[[sha(f),f.name] for f in old]
