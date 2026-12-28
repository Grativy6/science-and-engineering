"""Read the two public desk outcomes without private prompts or model data."""
from pathlib import Path
import hashlib,json
def desk_pairs():
    p=Path(__file__).resolve().parents[2]/"ember-core/two-desks/signals.json"
    out={}
    for row in json.loads(p.read_bytes())["runs"][:4]:
        def asks(k):
            if row[k] not in ([13,0],list(range(1,13))+[0]):raise ValueError(k)
            return int(len(row[k])==13)
        a,b=asks("actor"),asks("reader")
        out[f"pair{b}{a}"]=dict(ask=a,draft=b,source=hashlib.sha256(p.read_bytes()).hexdigest())
    return out
