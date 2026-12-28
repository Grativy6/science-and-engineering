"""Build the offline comparison after recomputing the retained evidence."""
import json,sys
from compare import calculate,REC,HERE,read,check
def page():
    rows=calculate()
    saved=REC/"results.json"
    if saved.exists():check(read(saved)==rows,"audit drift")
    form=(HERE/"player.html.in").read_text(encoding="utf8")
    check(form.count("__REPORTS__")==1,"template")
    return form.replace("__REPORTS__",json.dumps(rows,separators=(",",":")))
if __name__=="__main__":
    html=page()
    file=HERE/"Short-Circuit.html"
    if "--check" in sys.argv:
        check(file.read_text(encoding="utf8")==html,"page drift")
    else:
        with file.open("x",encoding="utf8",newline="\n") as f:f.write(html)
    print("PASS",file.name,len(html.encode("utf8")),"bytes")
