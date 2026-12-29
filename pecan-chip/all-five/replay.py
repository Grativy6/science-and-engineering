"""Portable source checks, no publication, no design writes."""
from trials import *
from simulate import invoke
import tempfile

def validate():
    pins()
    with tempfile.TemporaryDirectory() as d:
        rows,counts=emit(Path(d))
    assert counts==json.loads((LAB/'counts.json').read_text())
    receipt=hashlib.sha256('\n'.join(rows).encode()).hexdigest()
    assert receipt=='210b5514b9271b7fcd0fafb01d7409d2bdc47ec2cc2126e3f45af95f18468253'
    from compare import examples
    readings=json.loads((LAB/'comparison.json').read_text())
    assert sum(map(len,readings.values()))==353
    stream=[]
    for i,(tag,x,y,masks,err) in enumerate(examples()):
        raw=tuple(value_mask(a,b,m) for a,b,m in zip(x,y,masks,strict=True))
        guard=tuple(127 if m not in (0,31) else v for m,v in zip(masks,raw,strict=True))
        serials=[blind(raw),blind(guard),blind(raw),blind(damaged(guard,24,err))]
        assert readings[tag].pop(0)==[masks[24],err,raw[24],guard[24],*[None if s is None else str(s) for s in serials]]
        flags=sum(int(s is not None)<<j for j,s in enumerate(serials))
        stream.extend([f'M {i} {raw[24]:02x} {guard[24]:02x}',f'C {i} {flags:01x} '+' '.join(f'{s or 0:016x}' for s in serials)])
    assert not any(readings.values())
    digest=hashlib.sha256('\n'.join(stream).encode()).hexdigest()
    assert digest=='9eff2a9fe693c2cb5ce870c02dd48fefde959b9c8e374334eba7215ef6746e07'
    if (LAB/'panel.in').exists():
        import viewer
        assert viewer.page()==(LAB/'All-Five.html').read_bytes()
    print('PASS original dependencies, 36970 clocked predictions and 353 comparisons',flush=True)
    return receipt,digest

if __name__=='__main__':
    if sys.argv[1:] not in ([],['--all']):raise ValueError('Use --all to include RTL and symbolic checks')
    receipt,digest=validate()
    if '--all' in sys.argv:
        for f,required in [('simulate.py',receipt),('compare.py',digest),('formal.py','omit slot 33 36 frames, discrepancy SATISFIABLE')]:
            result=invoke(LAB,[sys.executable,'-B',f])
            assert required in '\n'.join(result)
            print('PASS',f,flush=True)
