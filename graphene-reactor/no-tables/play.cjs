// Node 18+, no packages. Use only with the trusted viewer in this folder.
'use strict';
const fs = require('node:fs'), path = require('node:path');
const vm = require('node:vm'), assert = require('node:assert/strict');
const name = 'No-Tables.html';
const source = fs.readFileSync(path.join(__dirname,name),'utf8');
const script = source.match(/<script id="logic">([\s\S]*?)<\/script>/);
assert(script,'Missing arithmetic model');
const m = vm.runInNewContext(script[1]+'\nNoTables',{}, {filename:name,timeout:1200});

function classify(first,second) {
  function path(hold,cut) {
    const state=hold(first), threshold=cut(state);
    return {state,bits:state.toString(2).padStart(5,'0'),threshold,
      result:second>=threshold?'M':'E'};
  }
  const recurrence=path(m.hold21,m.cut21), leading=path(m.hold31,m.cut31);
  return {first,second,recurrence,leading,disagree:recurrence.result!==leading.result};
}
const args=process.argv.slice(2);
let report;
if (!args.length) {
  const middle=classify(1351911,5774608), ends=classify(1715477,5774608);
  const edge=classify(1153926,5432410), impossible=classify(1351911,5700000);
  assert([middle,ends,edge].every(x=>!x.disagree));
  assert(middle.leading.result==='M' && ends.leading.result==='E' && edge.leading.result==='M');
  assert(impossible.disagree);
  report={middle,ends,edge,impossible};
} else if(args[0]==='tags' && args.length===1) {
  // Same source and verdict each time. The receiver can miss frames.
  let phase=0,last=null;
  report=[true,true,false,true,false,false,true].map((receive,k)=>{
    phase^=1;
    const test=!receive?'missed':last===null?'first':last===phase?'repeat':'expected';
    if(receive)last=phase;
    return {event:k+1,source:9,phase,result:'M',receive,test};
  });
  assert(report[3].test==='repeat' && report[6].test==='expected');
} else if(args.length===2 && args.every((v,k)=>/^\d+$/.test(v)&&Number(v)<2**(22+k))) {
  report=classify(...args.map(Number));
} else {
  console.error('node play.cjs [tags | unsigned-first-code unsigned-second-code]');
  process.exit(2);
}
console.log(JSON.stringify({synthetic:true,report},null,2));
