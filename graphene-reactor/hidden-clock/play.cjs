// Replay the model from the trusted companion HTML. No packages required.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = 'Hidden-Clock.html';
const html = fs.readFileSync(path.join(__dirname, file), 'utf8');
const model = html.split('<script id="hidden-model">')[1].split('</script>')[0];
const H = vm.runInNewContext(model+'\nHidden', {}, {filename: file, timeout: 1500});
const [cmd = '.053', second, third] = process.argv.slice(2);
const usage = 'node play.cjs [.0528 ... .053 | switch | lamps | pair M_period E_period]';
const close = (x,y) => Math.abs(x-y) < 1e-12;
function valid(condition) {
  if (!condition) {
    console.error(usage);
    process.exit(2);
  }
}
function report(details) {
  console.log(JSON.stringify({synthetic: true, times: 'pulse intervals', ...details}, null, 2));
}
function inspect(m,e) {
  const scores = H.pair(m,e), witness = H.witness(m,e);
  const distance = Math.max(...witness.middle.map((v,i) => Math.abs(v-witness.ends[i])));
  assert(close(distance/2,scores.critical));
  return {periodM:m, periodE:e, ...scores, witness};
}
if (cmd==='pair') {
  const m=Number(second), e=Number(third);
  valid(process.argv.length===5 && [m,e].every(x=>x>=.1437 && x<=.14397));
  report({units:'per-reading error', ...inspect(m,e)});
} else if (cmd==='lamps') {
  valid(second===undefined);
  const examples = ['A','B','C','E'].map(k=>{
    const d = H.demo(k);
    assert(d.lit.join('')===(k==='E'?'':k));
    return d;
  });
  report({error:.053,examples});
} else {
  const error=cmd==='switch'?H.transition:Number(cmd);
  valid(second===undefined && error>=.0528 && error<=.053);
  const limits=H.windows(error);
  function span(known) {
    const corners = H.corners(error,known);
    const result={};
    for (const [name, {m,e}] of Object.entries(corners)) {
      const record=inspect(m,e);
      result[name]={...record,verdict:close(record.critical,error)?'boundary to numerical precision':
        record.critical>error?'separate':'overlap'};
    }
    return result;
  }
  const hidden=span(false), revealedRangeWithHiddenClocks=span(true);
  assert(close(Math.min(...Object.values(hidden).map(c=>c.critical)),error));
  if(cmd==='switch'){
    assert(Object.values(hidden).every(c=>close(c.critical,error)));
    assert(close(hidden.B.witness.midpoint[0],hidden.A.witness.ends[0]-error));
    assert(close(hidden.B.witness.midpoint[1],hidden.A.witness.midpoint[1]));
  }
  report({limits,transition:H.transition,units:'per-reading error',
    note:'Radii are suprema. Endpoints are included here to show what goes wrong at equality.',
    hidden, revealedRangeWithHiddenClocks});
}
