"""Export the controller's small transition graph without the observer."""
from pathlib import Path
import json
import sys
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import lights_out as m


def graph():
    states=[m.Link()]
    indices={states[0]:0}
    rows=[]
    for q in states:
        nxt=[m.act(q,a) for a in ("tick","M","E","drop")]
        for name in m.ENDPOINTS:
            active=m.program_loss(q,name)
            for raw in (0,255):
                nxt.append(m.cut(q,name,raw if active else None))
        for t in nxt:
            if t not in indices:
                indices[t]=len(states)
                states.append(t)
        rows.append([*q,m.write_address(q.tx,q.left),m.write_address(q.rx,q.right),*[indices[t] for t in nxt]])
    if len(rows)!=180:
        raise ArithmeticError("changed transition graph")
    return rows


if __name__=="__main__":
    rows=graph()
    if "--check" in sys.argv:
        page=(root/"Lights-Out.html").read_text(encoding="utf8")
        embedded=json.loads(page.split('id="states">')[1].split('</script>')[0])
        if embedded!=rows:raise ArithmeticError("rebuild the page")
        print("180 embedded states and all ten control paths agree with the model.")
    else:
        print(json.dumps(rows,separators=(",",":")))
