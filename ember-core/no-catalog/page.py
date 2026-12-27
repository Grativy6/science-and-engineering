"""Build or verify the offline demonstration. The test cases are never used by boot()."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
data=json.loads((here/"cases.json").read_bytes())
page=(here/"player.html.in").read_text(encoding="utf8")
for marker,s in [("%%DECODER%%",(here/"decoder.js").read_text(encoding="utf8")),
                 ("%%EXAMPLES%%",json.dumps(data,separators=(",",":")))]:
    if page.count(marker)!=1:raise ValueError(marker)
    page=page.replace(marker,s)
if sys.argv[1:]==["--check"]:
    if (here/"No-Catalog.html").read_text(encoding="utf8")!=page:raise ValueError("stale page")
    print("PASS page")
elif len(sys.argv)==2:
    with Path(sys.argv[1]).open("x",encoding="utf8",newline="\n") as f:f.write(page)
else:raise SystemExit("Use a fresh output path or --check")
