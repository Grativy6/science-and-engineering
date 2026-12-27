"""Reset the isolated compact tail in every reachable pending-witness cycle."""
from exhaust import instrument, HERE, build, run, json, sys, tempfile, Path

with tempfile.TemporaryDirectory(prefix="crate-cuts-") as td:
    tmp=Path(td)
    files=instrument(tmp)[:-1]+[HERE/"cuts.cpp"]
    exe=build(tmp,32,"probe",list(map(str,files)))
    data=json.loads(run(tmp,exe,timeout=700))
print("PASS",data,flush=True)
if len(sys.argv)==2:
    with open(sys.argv[1],"x",encoding="utf8") as out:
        json.dump(data,out,indent=1)
