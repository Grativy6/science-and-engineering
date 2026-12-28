"""Rebuild and check a self-contained viewer from the measured data."""
from compare_runs import compute, get, REC, HERE, need
import sys,json
def page():
    rows=compute()
    need(rows==get(REC/"results.json"),"audit changed")
    form=(HERE/"player.html.in").read_text(encoding="utf8")
    need(form.count("__RESULTS__")==1,"template")
    return form.replace("__RESULTS__",json.dumps(rows,separators=(",",":")))
if __name__=="__main__":
    html=page()
    f=HERE/"Both-Ends.html"
    if "--check" in sys.argv:
        need(f.read_text(encoding="utf8")==html,"viewer")
    else:
        with f.open("x",encoding="utf8",newline="\n") as out:out.write(html)
    print("PASS",len(html.encode("utf8")),"offline bytes")
