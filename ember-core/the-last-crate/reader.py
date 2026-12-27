"""Assemble fixed one-lane readers. Reuse the Shorter Shifts drivers unchanged."""
from pathlib import Path
import json, sys, tempfile

HERE = Path(__file__).resolve().parent
EARLIER = HERE.parent/"shorter-shifts"
sys.path.insert(0,str(EARLIER))
import compose

prior_sources = compose.sources
need = compose.old.need


def sources(bits, folder, online=True, lanes=1):
    need(bits in (32,33) and lanes==1,"one-lane readers only")
    files = prior_sources(folder,online,1)
    prefix = (folder/"prefix.sv").read_text(encoding="utf8")
    need(prefix.count("LANES=1") == 2 and ".LANES(LANES)" in prefix,"phase lanes")
    # Select the correct format while assembling a fresh temporary build.
    # Only the compact tail changes. Keep the one-lane general reader as a control.
    tail = folder/"skip.sv"
    need(tail in files and tail.is_file(),"no crate stage")
    if bits==32:
        tail.write_bytes((HERE/"closing.sv").read_bytes())
    return files


def bind(bits):
    # The inherited drivers take a source factory with a (folder, online, lanes)
    # signature. Each run is a fresh process that imports them after binding.
    def selected(folder,online=True,lanes=1):
        return sources(bits,folder,online,lanes)
    compose.sources = selected
    return selected


def main():
    if len(sys.argv)!=3:
        raise SystemExit("Pass 32 or 33 and a fresh folder. Set first_light BITS to the same width.")
    bits=int(sys.argv[1])
    for path in sources(bits,Path(sys.argv[2]).resolve()):
        print(path.name)


if __name__=="__main__":
    main()
