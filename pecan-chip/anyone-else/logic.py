from specimens import *
def check(text):
    names,runs=cases()
    accepted=[s for s in text.splitlines() if s.startswith(('CASE ','PASS ','LAST '))]
    assert len(accepted)==2*len(runs)+1 and accepted[-1]==f'PASS {len(runs)} complete frames'
    for i,item in enumerate(runs):
        line=accepted[2*i+1]
        want=f"CASE {i} {h(names[item['l']])} {h(names[item['r']])} {item['word']} {item['flag']}"
        assert line==want,(line,want)
        lm,rm=[int(item[k],16)&0x7fffffff for k in ('lm','rm')]
        prev1=int(any(k<31 for k in item['lost']))
        prev2=int(any(m not in (0,0x7fffffff) for m in (lm,rm)))
        assert accepted[2*i]==f'LAST {i} {prev1}{prev2}'
    return '\n'.join(accepted)+'\n'
