// Browserless replay. Run only with the trusted Three-Contacts.html in this folder.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const arg = process.argv[2];
const epsilon = arg === undefined ? null : Number(arg);
if (arg !== undefined && (!arg.trim() || !Number.isFinite(epsilon) || epsilon < 0 || process.argv.length !== 3)) {
  console.error('Usage: node play.cjs [nonnegative absolute error]');
  process.exit(2);
}

// Reuse the page's actual cases and step responses, up to the UI initialization.
const file = 'Three-Contacts.html';
const html = fs.readFileSync(path.join(__dirname, file), 'utf8');
const start = html.indexOf('const designs = [');
const end = html.indexOf('let mode=', start);
assert(start !== -1 && end > start, 'Cannot find the lab model');
const { designs, evaluate } = vm.runInNewContext(
  html.slice(start, end) + '\n({designs, evaluate})', {}, {filename: file, timeout: 1500}
);
const tol = 1e-12;
const close = (a, b) => Math.abs(a - b) < tol;

function replay(design, name) {
  const {times, threshold} = design;
  const error = epsilon ?? threshold;
  const cases = design.delays.map((_, i) => {
    const {readings, delay, gaps, mid} = evaluate(design, i);
    assert(close(Math.max(...gaps), threshold), 'Half-gap mismatch');
    // The intersection at threshold is horizontal. Its endpoints may coincide.
    const halfWidth = Math.max(0, threshold - gaps[0]);
    assert(close(gaps[1], threshold), 'Unexpected second difference');
    const left = [mid[0] - halfWidth, mid[1]];
    const right = [mid[0] + halfWidth, mid[1]];
    for (const point of [left, right]) {
      for (const values of readings) {
        assert(values.every((v, k) => Math.abs(v - point[k]) <= threshold + tol));
      }
    }
    return {id: name === 'menu' ? 'menu' : 'ABC'[i],
      middle: {delay: delay[0], readings: readings[0]},
      ends: {delay: delay[1], readings: readings[1]},
      atThreshold: close(left[0], right[0]) ? {point: mid} : {segment: [left, right]}};
  });
  const verdict = epsilon === null ? 'touching at threshold' :
    close(error, threshold) ? 'numerical boundary' : error < threshold ? 'separate' : 'overlap';
  return {times, threshold, error, verdict, cases};
}

const optimal = replay(designs[0], 'optimal');
const menu = replay(designs[1], 'menu');
const [a, b, c] = optimal.cases.map(x => x.atThreshold);
assert(b.point.every((v, k) => close(v, a.segment[0][k])), 'A and B must share a record');
assert(!close(b.point[1], c.point[1]), 'C must have a distinct record');
console.log(JSON.stringify({synthetic: true, tau: 0.2, delayRange: [0, 0.08],
  menu, optimal, gainPercent: 100 * (optimal.threshold / menu.threshold - 1),
  sharedByAandB: b.point}, null, 2));
