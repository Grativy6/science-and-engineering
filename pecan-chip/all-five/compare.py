"""Both listeners see the same exercise. The misplaced observer is a negative control."""
from trials import *
from simulate import invoke,tempfile

def examples():
    x,y,t=frame(ROWAN),frame(ALDER),frame(T)
    z=frame(imitate(T,[24]))
    assert z[24]==t[24] and z!=t
    # Compare all choices on the final mark, with three different histories.
    for mask in range(32):
        yield 'rebuild',x,y,(0,)*12+(31,)*12+(mask,)+(0,)*8,0
        yield 'same last',t,z,(0,)*24+(mask,)+(0,)*8,0
        yield 'whole Birch',t,t,(0,)*24+(mask,)+(0,)*8,0
    # Toss each possible byte mask at a single internal rejection.
    assert frame(8)[24]==31
    for err in range(256):
        yield 'damage',frame(8),frame(8),(0,)*24+(16,)+(0,)*8,err
    # Two perfectly legitimate handoffs at equal marks 7 and 14.
    yield 'safe moves',frame(A),frame(B),tuple(31 if i in (6,13) else 0 for i in range(33)),0

def comparison(src):
    expected=[];lines=[];report={}
    for i,(tag,x,y,masks,err) in enumerate(examples()):
        raw=tuple(value_mask(a,b,m) for a,b,m in zip(x,y,masks,strict=True))
        safe=tuple(127 if m not in (0,31) else v for m,v in zip(masks,raw,strict=True))
        ids=[blind(raw),blind(safe),blind(raw),blind(damaged(safe,24,err))]
        verdict=sum(int(v is not None)<<k for k,v in enumerate(ids))
        expected.append(f'M {i} {raw[24]:02x} {safe[24]:02x}')
        expected.append(f'C {i} {verdict:01x} '+' '.join(f'{v or 0:016x}' for v in ids))
        lines.append(f'{i} {encode_line(x,8):x} {encode_line(y,8):x} {encode_line(masks,5):x} {err:x}')
        report.setdefault(tag,[]).append([masks[24],err,raw[24],safe[24],*[str(v) if v is not None else None for v in ids]])
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        (d/'compare.txt').write_text('\n'.join(lines)+'\n')
        invoke(d,['iverilog','-g2012','-s','compare','-o','probe',*src,LAB/'test/compare.sv'])
        rows=[l for l in invoke(d,['vvp','probe']) if l.startswith(('M ','C '))]
        assert rows==expected
    assert [r[0] for r in report['rebuild'] if r[4]]==[16,18,20,22]
    assert all(not r[5] for r in report['rebuild'])
    assert [r[0] for r in report['same last'] if r[5]]==[0,31]
    assert all(r[4]==str(T) for r in report['same last'])
    assert [r[1] for r in report['damage'] if r[-1]]==[0x60]
    assert report['safe moves'][0][4:]==[str(A)]*4
    print('PASS',len(lines),'side-by-side frames',hashlib.sha256('\n'.join(rows).encode()).hexdigest())
    print('Alder masks 16 18 20 22 produce false Birch only with blind or misplaced observation')
    print('Equal final mark: 30/30 splits blocked, both whole choices accepted')
    print('Rejected byte 0x7f at mark 25, serial 8: 0x60 is the only one of 256 XOR masks that restores it')
    return report

if __name__=='__main__':
    pins()
    result=comparison(sources())
    if sys.argv[1:]==['--record']:
        with (LAB/'comparison.json').open('x') as f:f.write(json.dumps(result,separators=(',',':'))+'\n')
    assert result==json.loads((LAB/'comparison.json').read_text())
