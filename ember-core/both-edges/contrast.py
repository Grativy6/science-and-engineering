"""Clock the original radix-two divider through exactly the same output bridge."""
from pathlib import Path
import edges,bench,json,sys,tempfile


def old_times(bits,dual):
    raw=2034 if bits==32 else 1945
    capture=((raw+1)//2 if dual else raw)+1
    return dict(raw=raw,capture=capture,ready=capture+1,reply=capture+10)


if __name__=="__main__":
    # The state rewriter distinguishes an assignment from a comparison.
    # With a six-bit unsigned count, <=32 is the same condition as <33.
    edges.resolve=lambda s:edges.change(s,"if(count<=32)","if(count<33)")
    bench.times=old_times
    bench.samples=[json.loads(Path(sys.argv.pop(1)).read_bytes()) for _ in range(3)]
    with tempfile.TemporaryDirectory(prefix="old-digit-") as d:
        cpp=edges.read(edges.HERE/"bench.cpp")
        edges.need(cpp.count("17")==3,"divider assertions changed")
        bench.HERE=Path(d)
        (bench.HERE/"bench.cpp").write_text(cpp.replace("17","33"),encoding="utf8")
        edges.four(bench.sample)
