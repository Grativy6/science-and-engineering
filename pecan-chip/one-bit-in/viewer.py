from boundary import *
def page():
    data=json.loads((L/'cases.json').read_bytes())
    assert data==cases()
    text=(L/'panel.in').read_text(encoding='utf8')
    assert text.count('__DATA__')==1
    return text.replace('__DATA__',json.dumps(data,separators=(',',':'))).encode()
if __name__=='__main__':
    target=L/'One-Bit-In.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert page()==target.read_bytes()
    print('PASS 20 stories')
