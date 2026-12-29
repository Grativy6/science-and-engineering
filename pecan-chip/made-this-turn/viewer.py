from histories import *
def page():
    pins()
    records=json.loads((L/'histories.json').read_bytes())
    assert records==build()
    text=(L/'panel.in').read_text(encoding='utf8')
    assert text.count('__CASES__')==1
    return text.replace('__CASES__',json.dumps(records,separators=(',',':'))).encode()
if __name__=='__main__':
    target=L/'Made-This-Turn.html'
    if '--build' in sys.argv:target.write_bytes(page())
    assert target.read_bytes()==page()
    print('PASS paired stories')
