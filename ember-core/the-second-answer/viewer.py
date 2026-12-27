"""Pack the same read-only tables used by the chip bench into an offline lab."""
from base64 import b64encode
from pathlib import Path
import sys
from knowledge import Policy,HERE,require

def build():
    p = Policy()
    a,b = p.rom()
    require(len(p.states)==4118 and max(len(r.keys()-{-1}) for rows in p.rows[1:] for r in rows)<512,
            "unexpected layout")
    page = (HERE/"desk.html.in").read_text(encoding="utf8")
    for code,binary in [("HEADS",a),("PAIRS",b)]:
        require(page.count("@@"+code+"@@")==1,code)
        page = page.replace("@@"+code+"@@",b64encode(binary).decode("ascii"))
    return page

if __name__=="__main__":
    html = build()
    if sys.argv[1:]==["--check"]:
        require((HERE/"The-Second-Answer.html").read_text(encoding="utf8")==html, "stale page")
        print("PASS embedded policy, logic and offline layout")
    elif len(sys.argv)==2:
        with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:f.write(html)
    else:
        raise SystemExit("Use --check or provide a fresh output file")
