"""Owner-only transfer from The Same Listener's complete synthetic history."""
import argparse
import json
from pathlib import Path
from compact import compile_profile,positions,encode,normalized,operate,answer,require
from catalog import Catalog,collect
from replay import prepare,reconstruct


def repack(log,catalog=None):
    receipt=prepare(log)
    groups,_=reconstruct(log["family"],log["events"])
    possible=positions({w for state in groups for w in state})
    p=compile_profile(possible)
    n,k=receipt["stock"],log["capacity"]
    direct=encode(p,n,k)
    out={"owner_only":True,"source_128":receipt["protected_record"],
         "direct_56":f"{direct:014x}","catalog_24":None,"catalog_status":"not requested"}
    require(all(operate(direct,q)[0]==answer(p,q) for q in range(7)),"direct conversion")
    if catalog is not None:
        shape,base,width=normalized(p)
        j=catalog.class_for.get(shape)
        # Check every possible owner's slot before *selecting* the format.
        # No choice of reader depends on the actual member.
        if j is None or not all((v-base,c) in catalog.entries[j][1] for v,c in possible):
            out["catalog_status"]="use direct for the whole audience"
        else:
            code=catalog.encode(p,n,k)
            restored,x,y=catalog.restore(code)
            require((x,y)==(n,k) and all(answer(restored,q)==answer(p,q) for q in range(7)),
                    "catalog conversion")
            out.update(catalog_24=f"{code:06x}",catalog_status="covered")
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("log",nargs="+",type=Path,help="one or more complete synthetic owner logs")
    cli.add_argument("--catalog",action="store_true",help="also rebuild the finite catalog once in memory")
    args=cli.parse_args()
    c=Catalog(collect()[0]) if args.catalog else None
    for path in args.log:print(json.dumps(repack(json.loads(path.read_bytes()),c)))
