"""Optional: reproduce the ROM in a new folder using an unpacked BearSSL 0.6."""
from derive import *
import subprocess as sp,tempfile,shutil
def build(lib,d):
    pins()
    d.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        a=Path(temp);f=a/'firmware';f.mkdir()
        for path in inputs():
            if path.parent.name=='firmware':shutil.copyfile(path,f/path.name)
        shutil.copyfile(L/'preview.c',f/'preview.c')
        (a/'compile.sh').write_text(swap((OLD/'compile.sh').read_text(),'start.S,verify.c,memory.c','start.S,preview.c,memory.c'))
        sp.run(['bash',a/'compile.sh',lib,d],check=True,timeout=160)
    if (L/'review.bin').exists():assert sha(L/'review.bin')==sha(d/'review.bin')
if __name__=='__main__':build(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
