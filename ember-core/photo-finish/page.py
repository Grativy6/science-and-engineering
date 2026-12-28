"""Offline reader race with verified timing results."""
from score import calculate,HOME,read,need,REC
import sys,json
def page():
    values=calculate()
    need(values==read(REC/"results.json"),"data changed since review")
    template=(HOME/"player.html.in").read_text(encoding="utf8")
    need(template.count("__DATA__")==1,"template")
    return template.replace("__DATA__",json.dumps(values,separators=(",",":")))
if __name__=="__main__":
    target=HOME/"Photo-Finish.html"
    html=page()
    if "--check" in sys.argv:
        need(target.read_text(encoding="utf8")==html,"stale page")
    else:
        with target.open("x",encoding="utf8",newline="\n") as out:out.write(html)
    print("PASS",target.name,len(html.encode("utf8")),"bytes")
