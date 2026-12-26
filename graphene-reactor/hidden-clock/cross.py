"""Numerical cross-check against One Clock, next to that lab. Python 3.9+, Node 18+.
Optional argument gives the path to Engineering's trusted try_clock.py.
"""
import json
import runpy
import sys
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
probe_path = Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'one-clock'/'try_clock.py'
probe = runpy.run_path(str(probe_path))['probe']
js = """
const html = require('fs').readFileSync(process.argv[1], 'utf8');
const body = html.split('<script id="hidden-model">')[1].split('</script>')[0];
const H = require('vm').runInNewContext(body+'\\nHidden', {}, {timeout:1500});
const tests=[];
for (let i=0; i<=64; i++) for (let j=0; j<=64; j++) {
  const t = k => (14370000+27000*k/64)/1e8;
  tests.push([t(i),t(j)]);
}
for (let err of [.053, H.transition, .0528]) {
  for (const known of [true, false]) for (const {m,e} of Object.values(H.corners(err,known))) tests.push([m,e]);
}
const rows=tests.map(([m,e])=>{
  const r=H.witness(m,e);
  const achieved=Math.max(...r.middle.map((x,i)=>Math.abs(x-r.ends[i])))/2;
  return [m,e,H.pair(m,e).critical,achieved,r.branch,r.mDelay,r.eDelay];
});
console.log(JSON.stringify(rows));
"""
rows = json.loads(subprocess.check_output(
    ['node','-e',js,str(here/'Hidden-Clock.html')], text=True, timeout=30))
worst, seen = 0.0, set()
for m,e,estimate,witness,branch,dm,de in rows:
    ref = probe(m,e,.053)['criticalError']
    difference = max(abs(estimate-ref),abs(witness-ref))
    if not (0 <= dm <= .08 and 0 <= de <= .08 and difference < 1e-12):
        raise ArithmeticError((m,e,estimate,witness,ref,dm,de))
    worst = max(worst,difference)
    seen.add(branch)
if len(rows)!=4243 or seen!={'A','B','C'}:
    raise ArithmeticError((len(rows),seen))
print("PASS.",len(rows),"period pairs including repeated boundary cases. A, B and C all active.")
print("Maximum absolute error against Engineering's probe and direct witnesses",worst)
