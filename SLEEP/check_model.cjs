// Run after verify_sleep.py, or against the two checked-in tables.
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const S = require("./model.js");
const p = S.base;
const read = name => fs.readFileSync(path.join(__dirname, name), "utf8");
assert.ok(read("SLEEP-Crossover.html").includes(read("model.js")), "Embedded model differs");
function rows(file) {
  const lines = read(file).trim().split(/\r?\n/);
  const labels = lines.shift().split(",");
  // These two CSVs contain only numbers and simple labels.
  const data = lines.map(line => Object.fromEntries(line.split(",").map((v,i)=>[labels[i],v])));
  assert.equal(data.length,120);
  return data;
}
let largest = 0;
function same(a,b) {
  const err = Math.abs(a-Number(b));
  assert.ok(err < 1e-11, String(a)+" vs "+String(b));
  largest = Math.max(err,largest);
}
same(S.boundary(p).h,2.5560677201408);
for (const r of rows("sleep_cycles.csv")){
  const q = S.run(p,+r.cycles,false,+r.phase_duration);
  same(Math.exp(q.logR),r.responsive_fraction);
  same(Math.exp(q.logF),r.fixed_fraction);
  same(q.edge,r.finite_log_edge_per_time);
  same(S.gain(p,q.h),r.long_run_log_edge_per_time);
}
for (const r of rows("sleep_horizon.csv")){
  const n = +r.cycles;
  const q = S.run(p,n);
  same(Math.exp(q.logR),r.fresh_responsive);
  same(Math.exp(q.logF),r.fixed);
  same(q.rel,r.fresh_log_ratio);
  same(Math.exp(S.run(p,n,true).logR),r.settled_responsive);
  same(S.finiteCeiling(p,n),r.fresh_loss_ceiling);
  same(S.ceiling(p),r.long_run_loss_ceiling);
}
console.log("Embedded code matches. 240 Python rows agree. Largest absolute difference",largest);
for (const [mod,kind] of [[{k:0},"tie"],[{d:0,c:0},"tie"],[{c:0},"switch"],[{c:1},"fixed"],[{d:0},"fixed"]]) {
  assert.equal(S.boundary({...p,...mod}).kind,kind);
}
let tested=0;
for(const k of [0,.01,.5,1,4])for(const d of [0,.005,.1,.4])for(const c of [0,.0001,.05,.2,1]) {
  const config={...p,k,d,c};
  S.check(config);
  const b=S.boundary(config);
  if(b.kind==="cross") {
    same(S.gain(config,b.h),0);
    assert.ok(S.gain(config,b.h*.99)<0 && S.gain(config,b.h*1.01)>0);
  }
  for(const h of [.1,1,2.4,3,12]) {
    let prior=Infinity;
    for(const n of [1,2,5,6,12,120]) {
      const q=S.run(config,n,false,h);
      const g=S.gain(config,h);
      assert.ok(q.logR<=1e-12 && q.logF<=1e-12);
      assert.ok(q.edge+1e-12>=g && q.edge<=prior+1e-12);
      same(S.run(config,n,true,h).edge,g);
      prior=q.edge;
      tested++;
    }
  }
}
console.log(tested, "additional finite cases and boundary checks passed.");
