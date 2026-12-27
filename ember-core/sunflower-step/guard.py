"""Carry forward the optional two-source demonstration on 33-bit words."""
from exact import sources,BASE,tempfile,Path,old,need,json,sys,change


def test(tmp,old_data):
    files=sources("exact",tmp/"source")
    # Switch the two synthetic IDs and the expected cold edge. No
    # changes to either guard, test protocol, owner inputs or answers.
    driver=(BASE/"route_test.cpp").read_text(encoding="utf8")
    driver=change(driver,"boot(unsigned id","boot(unsigned long long id")
    driver=change(driver,"339781956u","538170886u")
    driver=change(driver,"2413682474u","3839004782ULL")
    driver=change(driver,"cycle==132809","cycle==64815")
    path=tmp/"source"/"route_test.cpp"
    path.write_text(driver,encoding="utf8")
    files += [BASE/"next_receipt.sv",BASE/"route_test.sv",path]
    unit=old.build(tmp,33,"route_test",list(map(str,files)))
    data=json.loads(old.run(tmp,unit))
    need(len(data)==28 and data==old_data["trials"],"different guard observations")
    print("PASS 28 receipt traces through the 33-bit reader, labels, port, restart, veto and prior history")
    return data


if __name__=="__main__":
    prior=json.loads(Path(sys.argv[1]).read_bytes())
    with tempfile.TemporaryDirectory(prefix="sun-guard-") as d:
        result=test(Path(d),prior)
    if len(sys.argv)==3:
        with open(sys.argv[2],"x",encoding="utf8") as out:
            json.dump(result,out,indent=1)
