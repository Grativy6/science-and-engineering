// Offline reader. Keep this file beside the trusted Second-Pass.html from
// the same checkout. It runs the embedded model code without the browser UI.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync(path.join(__dirname,'Second-Pass.html'),'utf8');
const block = source.match(/<script id="second-pass-models">([\s\S]*?)<\/script>/);
if (!block) throw Error('Expected the Second Pass model script.');
const context = {Math};
vm.runInNewContext(block[1],context,{filename:'Second-Pass.html',timeout:3000});
const {ForgeWall:wall, ForgeFilm:film, ForgeTail:tail, ForgeEdges:edges, ForgeShapes:shapes} = context;
const profiles = ['flat','middle','ends'];

function shapeTable() {
  return profiles.map(name=>{
    const [a,b] = shapes.trials(name);
    return {name,shares:Array.from(shapes.weights[name]),peak60:a.peak,peak150:b.peak,
      gap:b.peak-a.peak,lower:a.peak<b.peak?60:150};
  });
}

function pointTie(h) {
  const d=edges.tieDuration(h);
  const bracket=edges.crossing(h);
  if(!bracket) throw Error('Numerical crossing outside the expected bracket');
  return {halfLife:h,duration:d,numerical:bracket.mid,
    peak60:edges.envelope(60,d,h).peak,peak150:edges.envelope(150,d,h).peak};
}

function compare(advance=150,window=.25,halfLife=3,sigma=0,seam=1,phase=0,n=120) {
  if(![150,-150,420].includes(advance) || ![0,1].includes(seam) ||
     ![120,240,480].includes(n) || !(halfLife>=.5 && halfLife<=10) ||
     !(sigma>=0 && sigma<=15) || !(phase>=0 && phase<=15))
    throw Error('Settings outside the guide’s ranges.');
  return [60,advance].map(speed=>{
    const r=wall.simulate({advance:speed,phase,width:300,window,halfLife,sigma,seam,n,steps:96},true);
    const later=tail.extend(r);
    return {advance:speed,window,halfLife,sigma,seam,phase,n,fine:r.summary.local,
      patch:r.summary.whole,sensor:r.summary.back,sensorWithTail:later.peak,
      dose:r.summary.total,uniform:r.summary.eligible};
  });
}

function transfer(scale=4,threshold=.5) {
  if(![1,2,4,8].includes(scale))throw Error('Block widths are 1, 2, 4 and 8.');
  const frame=wall.simulate({advance:150},true).frames.at(-1);
  const strip=film.deposit(frame,'edge').grid;
  const before=film.blocks(strip,scale);
  const grids={strip,cut:film.tear(strip),rearranged:film.tear(strip,24,true),
    stack:film.deposit(frame,'stack').grid,scatter:film.deposit(frame,'scatter').grid};
  return Object.entries(grids).map(([name,g])=>{
    const r=film.inspect(g,scale,threshold);
    return {name,scale,threshold,units:r.mass,covered:r.covered,largest:r.real.largest,
      spans:r.real.span,observed:r.observed.span,
      sameMeans:r.blocks.mass.every((x,i)=>x===before.mass[i])};
  });
}

function check(){
  const near=(x,y,eps=1e-10)=>assert(Math.abs(x-y)<eps,x+' vs '+y);
  let worst=0;
  for(let i=8;i<=320;i++){
    const h=i/16, tie=pointTie(h);
    const error=Math.abs(tie.duration-tie.numerical);
    worst=Math.max(worst,error);
    near(tie.duration,tie.numerical);
    near(tie.peak60,tie.peak150);
    const q=.5**(1/h), rate=Math.LN2/h;
    for(const d of [.125,.2,tie.duration,.4]){
      const a=edges.envelope(60,d,h),b=edges.envelope(150,d,h);
      const R=Math.expm1(rate*Math.min(d,.2))/Math.expm1(rate*d);
      const F=-Math.expm1(-rate*d)/(10*rate*d);
      near(b.peak-a.peak,F*q**4*(1-q)*((1+q)*R-1));
      for(const r of [a,b]){near(r.low,1);near(r.high,1);}
    }
  }
  const rows=shapeTable();
  assert.deepEqual(rows.map(r=>r.lower),[60,60,150]);
  for(const row of rows){
    near(row.shares.reduce((s,x)=>s+x,0),1);
    near(row.shares.reduce((s,x,i)=>s+x*(i+.5)*.35/4,0),.175);
    for(const speed of [60,150]){
      let peak=0;
      for(let i=0;i<5760;i++){
        const p=shapes.point(i/16,speed,row.shares);
        near(p.dose,1);
        peak=Math.max(peak,p.peak);
      }
      near(peak,row['peak'+speed]);
    }
  }
  const cold=compare(420,0), moving=compare(420,.25);
  near(cold[0].fine,cold[1].fine);
  assert(moving[0].fine>moving[1].fine);
  for(const seam of [0,1]){
    const [a,b]=compare(150,0,3,10,seam);
    assert(a.fine>b.fine && a.sensor<b.sensor);
    assert.equal(a.sensorWithTail<b.sensorWithTail,seam===1);
    for(const r of [a,b,...moving]){near(r.dose,12);assert(r.uniform);}
  }
  const [strip,cut,moved,stack,scatter]=transfer();
  assert(strip.spans && !moved.spans && moved.observed && moved.sameMeans);
  assert(!cut.spans && !cut.sameMeans && cut.observed);
  assert.equal(strip.units,moved.units);
  assert.equal(strip.units,stack.units);
  assert.equal(strip.covered,scatter.covered);
  assert(!transfer(1)[2].observed);
  return {halfLives:313,maxDurationDifference:worst,shapeRays:34560,
          checks:'Tie, dose, pulse shape, motion, late readings and transfer passed.'};
}

if(require.main===module){
  const [action='shapes',...args]=process.argv.slice(2);
  const choices={shapes:[shapeTable,0],tie:[pointTie,1],wall:[compare,7],cut:[transfer,2],check:[check,0]};
  const values=args.map(Number);
  if(!Object.hasOwn(choices,action) || args.length>choices[action][1] ||
     !values.every(Number.isFinite) || args.some(a=>a.trim()==='')){
    console.error('Use node play.cjs shapes | tie [h] | wall [step window h sigma seam phase n] | cut [scale threshold] | check');
    process.exitCode=1;
  }else{
    try{
      if(action==='tie' && !args.length)values.push(3);
      console.log(JSON.stringify(choices[action][0](...values),null,2));
    }catch(error){console.error(error.message);process.exitCode=1;}
  }
}
module.exports={shapeTable,pointTie,compare,transfer,check};
