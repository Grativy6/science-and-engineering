"""Compare all aligned logical steps in the two- and four-edge controllers."""
from pathlib import Path
import sys,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"both-ends"))
import ends

if __name__=="__main__":
    q=ends.quarter
    previous=q.sources
    def emit(bits,src,rate,joint=True,cut=0):
        q.sources=previous
        try:return ends.sources(bits,src,rate,"fast",cut)
        finally:q.sources=emit
    def run(fn):
        with q.tempfile.TemporaryDirectory() as temp:
            result=[fn(Path(temp)/f"{b}-{r}",b,r) for b in (32,33) for r in (2,4)]
        with Path(sys.argv[1]).open("x") as f:q.json.dump(result,f,indent=1)
    q.sources=emit
    q.timebook=lambda b,r:ends.schedule(b,r)
    q.run_all=run
    runpy.run_path(str(ends.QUARTER/"control.py"),run_name="__main__")
