"""Rebuild the viewer and host examples, optionally re-run the unmodified saved builds."""
import io,contextlib,json
from view import A,build,L,read,sys,sha256
from batch_check import results
from compare import compare
from read import test
def repeat(fn,folder,file):
    data=io.StringIO()
    with contextlib.redirect_stdout(data):fn(folder)
    assert data.getvalue().splitlines()==(A/file).read_text().splitlines(),file
    print("PASS fresh",file)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('keep assertions on')
    assert build()==(L/'Two-Nametags.html').read_bytes()
    assert json.loads(json.dumps(results()))==read(A/'batches.json')
    print('PASS viewer, layout manifests, exact bytes, batch cursor and duplicate controls')
    if sys.argv[1:]==['--all']:
        for folder in (A/'matched',A):
            repeat(test,folder,'exactread.txt')
            repeat(compare,folder,'exactcompare.txt')
    elif sys.argv[1:]:raise ValueError('use --all to run Icarus')
