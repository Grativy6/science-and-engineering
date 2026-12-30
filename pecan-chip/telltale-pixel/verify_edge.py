"""Drive the seven-edge monitor with the actual six panel patterns."""
from press import *
import tempfile, subprocess as sp

def main():
    seq=certify()
    addresses=' '.join(str(k) for k in seq)
    cards=list(images().values())
    trials=[];want=[]
    def add(t,h,omit=-1,veto=-1,bad_button=-1):
        s=seq[:3]+[0]+seq[3:]
        data=sum(int(cards[i][s[j]])<<j for j,i in enumerate(h))
        test=all(cards[i][s[j]]==cards[t][s[j]] for j,i in enumerate(h) if j!=3)
        full=int(max(omit,veto,bad_button)<0)
        trials.append(f'{t} {data} {omit} {veto} {bad_button}')
        want.append(f'{addresses} {full} {int(full and test)}')
        return full and test
    all_h=sorted({(a,)*k+(b,)*(7-k) for a,b,k in product(range(6),range(6),range(8))})
    for t,h in product(range(6),all_h):
        if add(t,h):assert t==h[3]
    assert len(want)==1116 and sum(x.endswith('1 1') for x in want)==38
    for i in range(7):
        if i!=3:add(3,[3]*7,omit=i)
        add(3,[3]*7,veto=i)
        add(3,[3]*7,bad_button=i)
    assert add(3,[3,3,3,2,3,3,3]) and add(3,[6]*7)
    with tempfile.TemporaryDirectory(prefix='moment-') as d:
        exe=Path(d)/'observer'
        sp.run(['iverilog','-g2012','-s','edge_tb','-o',exe,ROOT/'receipt.sv',ROOT/'edge.sv',ROOT/'edge_tb.sv'],check=True)
        got=sp.check_output(['vvp',exe],input='\n'.join(trials)+'\n',text=True,timeout=30).splitlines()
    assert len(want)==len(got)==1138
    for i,(x,y) in enumerate(zip(want,got)):assert x==y,(i,x,y)
    print('PASS compiled observer, 1116 histories and targets, 20 veto, missing or misplaced inputs and 2 expected limits')
    print('PASS 38/186 true press matches reported. 148 withheld. Zero of the other 930 reported.')
if __name__=='__main__':main()
