// Reuse the equations in the trusted offline viewer beside this script.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = 'Split-Ticks.html';
const text = fs.readFileSync(path.join(__dirname, file),'utf8');
const start = text.indexOf('const choices='), end = text.indexOf('function inspect(',start);
assert(start > 0 && end > start, 'Missing model');
const {choices,values,codes,threshold,quantize} = vm.runInNewContext(
  text.slice(start,end)+'\n({choices,values,codes,threshold,quantize})',
  {}, {filename:file, timeout:1000});

function compare(bits) {
  const M = codes(values.useM,bits), E = codes(values.useE,bits);
  return {bits,M,E,collision:M.every((x,i)=>x===E[i])};
}
function decode(i,j) {
  const cutoff = threshold(i);
  return {first:i, second:j, cutoff, shape:j>=cutoff?'M':'E'};
}
const args = process.argv.slice(2);
const rows = Object.values(choices).map(compare);
const cases = Object.fromEntries(Object.entries(values).map(([name,v])=>[name,decode(...codes(v,choices.win))]));
assert(rows[0].collision && !rows[1].collision && rows[2].collision && !rows[3].collision);
assert(cases.useM.shape==='M' && cases.useE.shape==='E');
assert(cases.edge.shape==='M' && cases.edge.cutoff===cases.edge.second);
assert.equal(quantize(.25,1),0);
assert.equal(quantize(.75,1),2);
let result;
if (!args.length) result = {allocations:rows,at22plus23:cases};
else if (args.length===2 && args.every((x,k)=>/^\d+$/.test(x) && Number(x)<2**(22+k))) {
  result=decode(Number(args[0]),Number(args[1]));
} else {
  console.error('Use node play.cjs or node play.cjs I J with unsigned 22-bit I and 23-bit J.');
  process.exit(2);
}
console.log(JSON.stringify({synthetic:true,...result},null,2));
