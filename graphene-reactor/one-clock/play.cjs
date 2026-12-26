// Run the numerical model embedded in this folder's trusted One-Clock.html.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const file = 'One-Clock.html';
const source = fs.readFileSync(path.join(__dirname, file), 'utf8');
const block = source.match(/<script id="clock-model">([\s\S]*?)<\/script>/);
assert(block, 'Clock model missing');
const C = vm.runInNewContext(block[1] + '\nClock', {}, {filename: file, timeout: 1500});
const args = process.argv.slice(2);
const [period = C.opt, error = .053] = args.map(Number);
if (args.length > 2 || args.some(a => !a.trim()) || !(period > 0 && period <= .5)
    || !(Number.isFinite(error) && error >= 0)) {
  console.error('Usage: node play.cjs [period in (0, 0.5]] [nonnegative absolute error]');
  process.exit(2);
}

function verdict(threshold) {
  if (Math.abs(threshold - error) <= 1e-12) return 'numerical boundary';
  return error < threshold ? 'separate' : 'overlap';
}

const times = [period, 2*period];
const result = C.closest(times);
const free = C.closest(C.free);
const {critical} = result;
const near = C.left <= period && period <= C.right;
const contacts = [];
if (near) {
  // The analytic branches only claim the local interval above.
  const {A, C: late, middleC} = C.curve(period);
  assert(Math.abs(critical-Math.min(A, late)) < 1e-12);
  for (const [name, d, m, e] of [['A', A, 0, 0], ['C', late, middleC, .08]]) {
    const readings = C.sample(times, m, e);
    assert(Math.abs(d-readings.critical) < 1e-12);
    if (Math.abs(d-critical) < 1e-12) contacts.push({name, ...readings});
  }
}
console.log(JSON.stringify({
  synthetic: true, times, knownPeriod: period, error,
  criticalError: critical, verdict: verdict(critical),
  freePair: {times: C.free, criticalError: free.critical, verdict: verdict(free.critical)},
  closestExample: result, localContactsWithinTolerance: near ? contacts : null,
  openPeriodWindowAtError053: C.windowAt(.053)
}, null, 2));
