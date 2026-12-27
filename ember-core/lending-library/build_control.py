"""Build the controller's shared test adapter with the installed Verilator."""
from reference import SOURCES,prepare,call
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache

@lru_cache()
def work():
    return TemporaryDirectory(prefix="librarian-control-")

def build():
    tmp=Path(work().name)
    files=prepare(tmp,SOURCES+["controller.cpp"])
    call(tmp,"verilator","--cc","--exe","--build","-j","2","--top-module","librarian",
         "-Wno-fatal","-Wno-WIDTH","-CFLAGS","-fPIC -std=c++17",
         "-LDFLAGS","-shared","-o","control.so",*files,timeout=300)
    return tmp/"obj_dir"/"control.so"
