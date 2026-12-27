"""Derive the hardware's seven address comparisons from the original ordering."""
from pathlib import Path
import subprocess,sys,tempfile,json
from functools import lru_cache
HERE=Path(__file__).resolve().parent

@lru_cache(None)
def layout():
    with tempfile.TemporaryDirectory(prefix="eight-layout-") as tmp:
        unit=Path(tmp)/"ranges"
        subprocess.run(["g++","-O2","-std=c++17","-I",HERE.parent/"no-catalog",
                        HERE/"layout.cpp","-o",unit],check=True,timeout=90)
        return json.loads(subprocess.check_output([unit],timeout=100))


if __name__=="__main__":
    print(layout())
