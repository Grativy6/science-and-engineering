// Replay the pure arithmetic from the trusted One-More-Bit.html beside this file.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = 'One-More-Bit.html';
const html = fs.readFileSync(path.join(__dirname,file),'utf8');
const start = html.indexOf('function even(v)');
const end = html.indexOf('function draw()',start);
assert(start > 0 && end > start, 'Lab model missing');
const {data,even} = vm.runInNewContext(html.slice(start,end) + '\n({data,even})',
  {}, {filename:file,timeout:1500});

const [command='22', history='auto'] = process.argv.slice(2);
if (command === 'check' && process.argv.length === 3) {
  for (const [x,y] of [[0.5,0],[1.5,2],[2.5,2],[3.5,4]]) assert.equal(even(x),y);
  const collisions = [];
  for (let b=0; b<23; ++b) {
    const trial = data(b,'auto');
    assert(trial.collision);
    assert.deepEqual(trial.M.codes,trial.E.codes);
    collisions.push({b, codes:trial.M.codes});
  }
  for (const name of ['old','new']) {
    const trial = data(23,name);
    assert(!trial.collision && trial.M.lamps.some(Boolean) && !trial.E.lamps.some(Boolean));
  }
  assert(!data(22,'old').collision);
  console.log(JSON.stringify({synthetic:true, collisions, checkedAt23:['old','new']},null,2));
} else if (/^(?:[0-9]|1[0-9]|2[0-3])$/.test(command) &&
           ['auto','old','new'].includes(history) && process.argv.length <= 4) {
  console.log(JSON.stringify(data(Number(command),history),null,2));
} else {
  console.error('Usage: node play.cjs [0..23] [auto|old|new]  or  node play.cjs check');
  process.exitCode=2;
}
