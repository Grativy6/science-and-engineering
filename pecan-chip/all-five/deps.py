"""Locate the original comparator and folded words or their portable kit copies."""
from pathlib import Path
import sys, hashlib
LAB=Path(__file__).resolve().parent
OLD=LAB/'baseline' if (LAB/'baseline').is_dir() else LAB.parent/'every-handoff'
sys.path.insert(0,str(OLD))
from codebook import A,B,T,ROWAN,ALDER,COUNT,encode,read,imitate,pack,wire
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sources():return [OLD/'next_mark.sv',OLD/'receiver.sv',LAB/'all_five.sv']
def pins():
    digests=(LAB/'baseline.sha256').read_text().splitlines()
    for line in digests:
        h,n=line.split()
        if h!=sha(OLD/n):raise ValueError('Changed reference '+n)
    if not __debug__:raise RuntimeError('Enable Python assertions')
