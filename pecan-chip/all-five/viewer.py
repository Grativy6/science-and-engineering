"""Embed measured last-mark results from the two-reader exercise."""
from deps import *
import json
def page():
    table=json.loads((LAB/'comparison.json').read_bytes())
    data=[table['rebuild'],table['same last']]
    for rows in data:
        assert len(rows)==32 and [r[0] for r in rows]==list(range(32))
        assert all(row[4]==row[6] for row in rows)
    assert encode(ROWAN)[24]==27 and encode(ALDER)[24]==2 and encode(T)[24]==11
    assert encode(A)[24]==19 and encode(B)[24]==16
    src=(LAB/'panel.in').read_text(encoding='utf8')
    assert src.count('__RUNS__')==1
    return src.replace('__RUNS__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    target=LAB/'All-Five.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert target.read_bytes()==page()
    print('PASS measured viewer')
