"""Exercise the revised, smaller spare groups as well as depth.py's original groups."""
import depth
from eight import change,read,HERE,Path,sys,both,json,need


def test(tmp,bits):
    # Keep the old boundary regression intact. Adapt only the independent
    # owner's partition in a fresh folder and replay every new endpoint.
    d=read(HERE/"depth.cpp")
    d=change(d,"if(small && s.p==1", """int h=std::min(s.x,T-a+1);
                if(h>230)b=std::min(b,a+15);
                else if(h>200)b=std::min(b,a+31);
                if(small && s.p==1""")
    d=change(d,"small?117:106","small?121:110")
    depth.HERE=tmp.parent/("drivers"+str(bits))
    depth.HERE.mkdir()
    (depth.HERE/"depth.cpp").write_text(d,encoding="utf8")
    r=depth.test(tmp,bits)
    need(r["groups"]==depth.deep[bits-32]["bands"],"band endpoints")
    return r


if __name__=="__main__":
    depth.deep=json.loads(Path(sys.argv.pop(1)).read_bytes())
    both(test)
