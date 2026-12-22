/* Optional solver for twelve centered pulses. Uses the existing Forge drum directly. */
(() => {
 const {el,knob,color,go,download,pages}=Lab;
 const v={width:150,halfLife:3,base:30,patch:9};
 const grid=Array.from({length:12},(_,i)=>30*i), sectors=Physics.sectors;
 grid.forEach((a,i)=>{el('baseStep').add(new Option(a+'°',a));el('optPatch').add(new Option('Patch '+sectors[i],i))});
 const inputs={get optWidth(){return v.width},set optWidth(x){v.width=x},get optLife(){return v.halfLife},set optLife(x){v.halfLife=x}};
 const sync=[
  knob('optKnobs','optWidth','Plume footprint',30,360,30,inputs,w=>w+'°',render),
  knob('optKnobs','optLife','Heat half-life',.5,10,.5,inputs,h=>h+' intervals',render)
 ];
 let rows,best,win,baseline;
 const fixed=x=>x.toFixed(6);
 const show=(id,x)=>el(id).textContent=x;
 const settings=a=>({advance:a,width:v.width,halfLife:v.halfLife,pulse:12,patch:v.patch});
 function simulate(a){
  const r=Physics.drum(settings(a)),peak=Math.max(...r.history.flatMap(p=>p.heat));
  const feasible=r.dose.every(d=>Math.abs(d-1)<1e-11);
  return {...r,a,feasible,peak,hits:r.history.map(t=>t.hits[v.patch])};
 }
 function render(){
  for(const f of sync)f();
  el('baseStep').value=v.base;
  el('optPatch').value=v.patch;
  rows=grid.map(simulate);baseline=rows[v.base/30];
  const ok=rows.filter(r=>r.feasible);
  const minimum=Math.min(...ok.map(r=>r.peak));
  win=ok.filter(r=>Math.abs(r.peak-minimum)<1e-11);
  best=win[0];
  show('bestAngles',v.width===360?'Any advance':win.map(r=>r.a+'°').join('  /  '));
  show('feasible',ok.length+' / 12 equal dose');
  show('bestValue',fixed(best.peak));show('baseName','Peak at '+v.base+'°');show('baseValue',fixed(baseline.peak));
  const gain=100*(1-best.peak/baseline.peak);
  show('gain',baseline.feasible?(Math.abs(gain)<1e-9?'Tie':gain.toFixed(2)+'%'):'Unequal');
  show('changeName',baseline.feasible?'Peak reduction':'Dose check');
  const which=sectors[v.patch];
  const vmin=Math.min(...baseline.dose),vmax=Math.max(...baseline.dose);
  let note=baseline.feasible?'Every patch gets 1 unit in both runs. ':'The '+v.base+'° run gives '+vmin.toFixed(3)+' to '+vmax.toFixed(3)+' units per patch, so it cannot win. ';
  if(v.width===360)note+='Each pulse coats the full circle uniformly.';
  else if(win.includes(baseline)) note+='Your comparison setting already achieves the minimum.';
  else if(v.width===300&&[60,300].includes(v.base))note+='The peak gap is '+fixed(baseline.peak-best.peak)+'. Rounding can hide the difference.';
  else note+='The first winning setting shown is '+best.a+'°. Its hottest patch at pulse 12 is '+sectors[best.heat.indexOf(best.peak)]+'.';
  show('explain',note);
  show('pulseHead','Patch '+which+' · 12 pulses');
  const strips=el('strips');strips.replaceChildren();
  const cell=(tag,txt)=>{const node=document.createElement(tag);node.textContent=txt;strips.append(node);return node};
  cell('span','');for(let i=1;i<=12;i++)cell('span',i);
  const full=30/v.width;
  for(const [run,tone] of [[baseline,color.amber],[best,color.mint]]){
   cell('label',run.a+'°').style.setProperty('--tone',tone);
   run.hits.forEach((d,i)=>{
    const tile=cell('div',d?d.toFixed(2).slice(1):'');
    tile.className='tile';
    if(d){tile.textContent=d===1?'1':d.toFixed(2).slice(1);tile.style.background=tone;tile.style.opacity=.28+.72*d/full}
    tile.title=run.a+'° · Pulse '+(i+1)+' · Dose '+fixed(d)+' · Heat '+fixed(run.history[i].heat[v.patch]);
    tile.setAttribute('aria-label',tile.title)
   });
  }
  const scale=Math.max(...rows.map(r=>r.peak));
  const list=el('speeds');
  for(const r of rows){
   let btn=list.children[r.a/30];
   if(!btn){btn=document.createElement('button');btn.onclick=()=>{v.base=r.a;render()};list.append(btn)}
   let winner=win.includes(r);
   const key=winner?'Optimal':r.feasible?'Equal dose':'Unequal';
   btn.style.setProperty('--tone',winner?color.mint:r.feasible?color.amber:'#9caeb8');
   btn.setAttribute('aria-pressed',r===baseline?'true':'false');
   btn.title='Dose range '+fixed(Math.min(...r.dose))+' to '+fixed(Math.max(...r.dose));
   btn.innerHTML='<span>'+r.a+'°</span><i><em style="width:'+(r.peak/scale*100)+'%"></em></i><span>'+fixed(r.peak)+'</span><small>'+key+'</small>';
  }
  const same=best===baseline;
  show('pairSave',same?'Save winner →':'Save both & compare →');
  show('downloadPair',same?'↓ Winner · JSON':'↓ Run pair · JSON');
  show('useBest','Open '+best.a+'° in Reactor →');
 }
 const chosen=()=>[...new Set([baseline.a,best.a])].map(settings);
 el('baseStep').onchange=e=>{v.base=+e.target.value;render()};
 el('optPatch').onchange=e=>{v.patch=+e.target.value;render()};
 el('fromDrum').onclick=()=>{Object.assign(v,{base:+el('advance').value,width:+el('width').value,halfLife:+el('halfLife').value,patch:+el('patch').value});render()};
 el('tryJ').onclick=()=>{Object.assign(v,{base:30,width:150,halfLife:3,patch:9});render()};
 el('try300').onclick=()=>{Object.assign(v,{base:60,width:300,halfLife:3,patch:6});render()};
 el('useBest').onclick=()=>{pages.reactor.restore(settings(best.a));go('reactor')};
 el('pairSave').onclick=()=>{for(const s of chosen())pages.runs.add(s);go('runs')};
 el('downloadPair').onclick=()=>download('forge-'+v.width+'deg.json',JSON.stringify({format:'graphene-forge-1',runs:chosen()},null,2),'application/json');
 el('optExport').onclick=()=>{
  const lines=[['width_deg','half_life_intervals','advance_deg','min_dose','max_dose','peak_heat','equal_dose','optimal']];
  for(const r of rows)lines.push([v.width,v.halfLife,r.a,Math.min(...r.dose),Math.max(...r.dose),r.peak,+r.feasible,+win.includes(r)]);
  download('forge-'+v.width+'deg.csv',lines.map(l=>l.join(',')).join('\r\n')+'\r\n','text/csv')
 };
 pages.optimal={render};
})();
