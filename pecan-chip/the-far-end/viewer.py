"""Use clocked trace results in the offline viewer."""
from trials import *
def page():
    records=json.loads((L/'results.json').read_bytes())
    cases=records['examples']
    assert all(len(rows)==32 for rows in cases.values())
    copy=[t for t in trials() if t.name=='identical observation']
    assert len(copy)==1 and copy[0].judge()==[T]*4 and records['groups']['identical observation']==[1]*5
    view=dict(copy=[str(T)]*4,examples=cases)
    template=(L/'panel.in').read_text(encoding='utf8')
    assert template.count('__RESULTS__')==1
    return template.replace('__RESULTS__',json.dumps(view,separators=(',',':'))).encode()

if __name__=='__main__':
    pins()
    target=L/'The-Far-End.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert target.read_bytes()==page()
    print('PASS viewer matches frame data')
