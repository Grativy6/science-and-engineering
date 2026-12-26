// Replay the equations from the trusted HTML file without a browser.
'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'), vm=require('node:vm');
const name='The-Handoff.html';
const source=fs.readFileSync(path.join(__dirname,name),'utf8');
const a=source.indexOf('const stages='), b=source.indexOf('function bank(',a);
assert(a>0 && b>a,'Viewer model missing');
const model=vm.runInNewContext(source.slice(a,b)+'\n({read,scene,tag,stages})',{}, {filename:name,timeout:1500});
function replay(stage,pulse,byte){
  const s=model.scene(stage,pulse==='M',byte,true);
  const selected=s.selector===0?'B':'A', work=model.read(s[selected]);
  assert(!work.invalid);
  const resume=work.slot?'need the original second sample or a confirmed gap':
    work.last?'reoffer the saved receipt':'need the original first sample';
  return {stage,moment:model.stages[stage][0],pulse,bytes:[s.A,s.B,s.selector],
    selected,work,receipt:model.tag(work.last),receiver:model.tag(s.sink),resume};
}
const args=process.argv.slice(2);
let output;
if(!args.length){
  output=[replay(4,'M',0),replay(7,'M',0),replay(8,'M',255),replay(10,'M',0)];
}else if(args.length===1 && args[0]==='check'){
  let cases=0;
  for(let s=0;s<12;s++)for(const kind of ['M','E'])for(let raw=0;raw<256;raw++){
    const {work,bytes}=replay(s,kind,raw);
    const savedFirst=s>3 || (s===3 && raw===0);
    const savedSecond=s>8 || (s===8 && raw!==0);
    assert.equal(work.slot,savedFirst&&!savedSecond?2:0);
    assert.equal(work.last,savedSecond?(kind==='M'?4:3):0);
    assert.equal(work.epoch,savedFirst?1:0);
    if([1,3,6,8].includes(s))assert.equal(bytes[s===1?1:s===6?0:2],raw);
    cases++;
  }
  output={cases,passed:true};
}else if(args.length===3 && /^(?:[0-9]|10|11)$/.test(args[0]) &&
    ['M','E'].includes(args[1]) && /^[0-9a-f]{2}$/i.test(args[2])){
  output=replay(Number(args[0]),args[1],parseInt(args[2],16));
}else{
  console.error('node play.cjs [check | stage-0-to-11 M-or-E two-hex-digits]');
  process.exit(2);
}
console.log(JSON.stringify({synthetic:true,output},null,2));
