"""No private kernel or Pydantic dependency to view the recorded examples."""
from pathlib import Path
import json,sys
L=Path(__file__).resolve().parent
def page():
    run=json.loads((L/'observed.json').read_text(encoding='utf8'))
    s=(L/'panel.in').read_text(encoding='utf8')
    if len(run['history'])!=20 or s.count('__TRACE__')!=1:raise ValueError('unexpected fixture')
    return s.replace('__TRACE__',json.dumps(run,separators=(',',':')).replace('<','\\u003c')).encode()
if __name__=='__main__':
    path=L/'Still-No.html'
    if '--build' in sys.argv:path.write_bytes(page())
    if path.read_bytes()!=page():raise ValueError('Viewer drift')
    print('PASS viewer and all 20 trace rows')
