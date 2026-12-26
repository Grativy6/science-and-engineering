// Browserless replay. Run with the trusted HTML file from this folder.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const name = 'Through-the-Detector.html';
const source = fs.readFileSync(path.join(__dirname, name), 'utf8');
function script(id) {
  const block = source.split('id="' + id + '">');
  assert.equal(block.length, 2, 'Missing or duplicate ' + id);
  return block[1].split('</script>')[0];
}
const scope = {};
vm.runInNewContext(script('detector-models'), scope, { filename: name, timeout: 3000 });
const { Detector: D, TwoReadings: R } = scope;
const data = JSON.parse(script('case-data'));

function pair(tau = .2, error = .02) {
  const { critical, first, second, mid } = R.margin(tau);
  return {
    tau, error, times: R.times, delayRange: [0, .08],
    middle: { delay: first, readings: R.pair(.2, tau, first) },
    ends: { delay: second, readings: R.pair(.3, tau, second) },
    criticalError: critical, midpointAtContact: mid,
    verdict: error + 1e-12 < critical ? 'separate' : 'overlap or numerical boundary',
    knownOnsetSingleCritical: R.critical(tau),
    menuBestAtThisTau: data.schedule.find(r => r.tau === tau)?.best ?? null
  };
}

function late(tau = .2) {
  const delay = D.tailDelay(tau);
  const samples = [.45, .6, .75].map(t => ({
    t, middle: D.y(.2, t, tau, delay), ends: D.y(.3, t, tau)
  }));
  return { tau, middleDelay: delay, endsDelay: 0, identicalFrom: D.interval + delay, samples };
}

function blind(id = 'B', calibration = 'unknown') {
  const c = data.holdouts[id === 'A' ? 0 : 1];
  const times = Array.from(R.times), values = c.obs.slice();
  if (calibration === 'third') {
    times.push(.31);
    values.push(D.y(c.x, .31, c.tau, c.lag));
  }
  const unknown = calibration === 'unknown';
  const region = unknown ? R.inverse(values, c.tau, .02)
                         : D.compatible(times, values, c.tau, .02, [c.lag]);
  return { id, calibration, tau: c.tau, delay: unknown ? [0,.08] : c.lag,
    times, values, error: .02, compatibleOuterShares: region,
    noSharingTie: D.tie, lowerPeakAdvance: D.decide(region) };
}

function heat() {
  return data.heat.map(r => ({
    spreadDegrees: r.sigma, profiles: ['middle','flat','ends'],
    method: r.sigma ? 'sampled Fourier' : 'point solution',
    gap150Minus60: r.sigma ? r.gaps : [.2,.25,.3].map(D.gap),
    lowerPeakAdvance: r.signs.map(s => s === null ? 'Hold' : s > 0 ? 60 : 150),
    cells720: r.coarse, cells1440: r.cells
  }));
}

function swap() {
  const m = [2,3,3,2], e = [3,2,2,3];
  return { middleThenEnds: R.convolve(m,e), endsThenMiddle: R.convolve(e,m),
    recordUnits: 'hundredths', calibrationTenths: [e, m] };
}

function check() {
  const contains = (region, x) => region.some(([l,h]) => l <= x + 1e-10 && h >= x - 1e-10);
  const close = (a,b) => assert(Math.abs(a-b) < 1e-11, a + ' vs ' + b);
  let trials = 0, decided = 0;
  assert.equal(data.schedule.length, 11);
  for (const { tau, standard } of data.schedule) {
    const m = R.margin(tau);
    close(m.critical, standard);
    const contact = R.inverse(m.mid, tau, m.critical);
    assert(contains(contact, .2) && contains(contact, .3));
    const tighter = R.inverse(m.mid, tau, Math.max(0, m.critical - 1e-8));
    assert(!contains(tighter, .2) || !contains(tighter, .3));
    close(R.margin(tau, 0).critical, R.critical(tau));
    for (const s of late(tau).samples) close(s.middle, s.ends);
    for (const lag of [0, .003, .023, .0435, .078, .08]) {
      for (let i = 0; i <= 50; i++) {
        const x = .2 + i * .002, v = R.pair(x, tau, lag);
        assert(contains(R.inverse(v, tau, 0), x));
        for (const a of [-.02, 0, .02]) for (const b of [-.02, 0, .02]) {
          const region = R.inverse([v[0]+a, v[1]+b], tau, .02);
          assert(contains(region, x));
          const winner = D.decide(region);
          if (winner !== 'unresolved') {
            assert.equal(winner, D.gap(x) > 0 ? '60' : '150');
            decided++;
          }
          trials++;
        }
      }
    }
  }
  assert.equal(trials, 30294);
  close(D.tie, .263047674332);
  close(R.critical(R.slowest(.02)), .02);
  assert.equal(blind('A').lowerPeakAdvance, '150');
  assert.equal(blind('B').lowerPeakAdvance, 'unresolved');
  assert.equal(blind('B','known').lowerPeakAdvance, 'unresolved');
  assert.equal(blind('B','third').lowerPeakAdvance, '150');
  assert.deepEqual(swap().middleThenEnds, swap().endsThenMiddle);
  assert.deepEqual(Array.from(swap().middleThenEnds), [6,13,19,24,19,13,6]);
  assert.equal(heat()[1].lowerPeakAdvance[1], 'Hold');
  return { responseTimes: data.schedule.length, trials, decided, unresolved: trials-decided,
    wrongDecisions: 0, knownOnsetTauLimitAtError02: R.slowest(.02), status: 'passed' };
}

const [mode = 'pair', ...args] = process.argv.slice(2);
const menu = { pair, late, blind, heat, swap, check };
function run() {
  if (!Object.hasOwn(menu, mode)) return;
  if (mode === 'pair' || mode === 'late') {
    if (args.length > (mode === 'pair' ? 2 : 1)) return;
    const [tau = .2, error = .02] = args.map(Number);
    if (args.some(a => !a.trim()) || !(tau >= .01 && tau <= 3.2 && error >= 0 && Number.isFinite(error))) return;
    return menu[mode](tau, error);
  }
  if (mode === 'blind') {
    const [id = 'B', cal = 'unknown'] = args;
    if (args.length > 2 || !['A','B'].includes(id) || !['unknown','known','third'].includes(cal)) return;
    return blind(id, cal);
  }
  if (!args.length) return menu[mode]();
}
const result = run();
if (result) console.log(JSON.stringify({ synthetic: true, mode, result }, null, 2));
else {
  console.error('node play.cjs pair [tau] [error] | late [tau] | blind [A|B] [unknown|known|third] | heat | swap | check');
  console.error('Use tau in [0.01,3.2] and a nonnegative, finite absolute error.');
  process.exitCode = 2;
}
