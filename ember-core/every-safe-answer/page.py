"""Check or generate the standalone viewer using the verified examples."""
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
cases=json.loads((HERE/"examples.json").read_bytes())
template=(HERE/"player.html.in").read_text(encoding="utf8")
if template.count("%%EXAMPLES%%")!=1:raise ValueError("template")
page=template.replace("%%EXAMPLES%%",json.dumps(cases,ensure_ascii=False,separators=(",",":")))
if sys.argv[1:]==["--check"]:
    if page!=(HERE/"Every-Safe-Answer.html").read_text(encoding="utf8"):raise ValueError("viewer data")
    print("PASS offline fixture")
elif len(sys.argv)==2:
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:f.write(page)
else:raise SystemExit("Pass a fresh file path or --check")
