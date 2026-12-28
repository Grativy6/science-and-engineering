"""Build the offline clock comparison from the audited data."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
folder=HERE


def render():
    result=json.loads((folder/"results.json").read_bytes())
    assert [(q["bits"],q["events"]) for q in result]==[(32,2),(32,4),(33,2),(33,4)]
    template=(HERE/"player.html.in").read_text(encoding="utf8")
    if template.count("@DATA@")!=1:raise ValueError("data binding")
    return template.replace("@DATA@",json.dumps(result,separators=(",",":")))


if __name__=="__main__":
    body=render()
    f=HERE/"Against-the-Clock.html"
    if sys.argv[1:]==["--write"]:
        with f.open("x",encoding="utf8",newline="\n") as h:h.write(body)
    elif body!=f.read_text(encoding="utf8"):raise ValueError("stale viewer")
    print("PASS two formats, two schedules, loaded and pin-only comparisons")
