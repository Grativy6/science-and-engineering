"""Compare the analytic envelope, the viewer and two earlier replays.

Run python cross.py [path-to-node] from a trusted checkout. Requires Python
3.9+, Node.js 18+ and the adjacent Three Contacts and Through the Detector labs.
"""
import json
from pathlib import Path
import runpy
import subprocess as sp
import sys

base = Path(__file__).resolve().parent
public = base.parent
original = public / "through-the-detector" / "check_detector.py"
contacts = public / "three-contacts"
page = base / "One-Clock.html"
solve = runpy.run_path(str(original))["margin"]
node = sys.argv[1] if len(sys.argv) > 1 else "node"


def check(test, message):
    if not test:
        raise ArithmeticError(message)


def run(cmd, data=None):
    return sp.run(cmd,input=data,check=True,encoding="utf8",stdout=sp.PIPE,timeout=25).stdout


print(run([sys.executable, "-I", "-B", str(contacts/"check_three_contacts.py")]).strip())
free = json.loads(run([node,str(contacts/"play.cjs")]))
demo = json.loads(run([node,str(contacts/"play.cjs"),".05"]))
check(demo["menu"]["verdict"] == "overlap" and demo["optimal"]["verdict"] == "separate","menu")
for key in ("menu","optimal"):
    design = free[key]
    check(abs(design["threshold"] - solve(design["times"],.2)) < 1e-12,key)

code = r"""
const fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(process.argv[1],'utf8');
const src=html.split('<script id="clock-model">')[1].split('</script>')[0];
const model=vm.runInNewContext(src+'\nClock',{}, {timeout:2000});
const tests=JSON.parse(fs.readFileSync(0,'utf8'));
const out=tests.map(t=>{
  const pair=[t,2*t],r=model.closest(pair),v=model.curve(t);
  return [r.critical,...r.delays,v.A,v.C,
    model.sample(pair,0,0).critical,model.sample(pair,v.middleC,.08).critical];
});
console.log(JSON.stringify(out));
"""
periods = [j/4000 for j in range(1,2001)]
close = [(.14386+i/10000000) for i in range(501)]
special = [.14388735275586672,.14388433974185352,.14388869759820447,
           .14392359476232258,.2877672633067398/2,.14389,.143887,.136,.16,1e-8]
all_times = periods+close+special
rows = json.loads(run([node,"-e",code,str(page)],json.dumps(all_times)))
check(len(rows)==len(all_times)==2511,"coverage")
worst = 0
for i,(t,(js,m,e,A,C,atA,atC)) in enumerate(zip(all_times,rows)):
    check(-1e-12 <= m <= .08+1e-12 and -1e-12 <= e <= .08+1e-12,"delay")
    reference = solve((t,2*t),.2)
    diff = abs(js-reference)
    worst = max(worst,diff)
    check(diff<1e-12 and reference <= .0530034024739935+1e-12, (i,t,reference,js))
    if len(periods)<=i<len(periods)+len(close):
        check(max(abs(A-atA),abs(C-atC),abs(reference-min(A,C)))<1e-12, ("envelope",t))
    if i>=len(periods)+len(close):
        print("period",t,"error threshold",reference)
s = rows[-len(special):]
check(abs(s[0][0]-.05300340247399343)<1e-12,"optimum")
check(all(abs(s[i][0]-.053)<1e-12 for i in (1,2)), "window")
check(s[5][0]<.053<s[6][0], "five/six decimals")
print("PASS",len(rows),"numerical comparisons,",len(close),"local branch tests, worst absolute difference",worst)
