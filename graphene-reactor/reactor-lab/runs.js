(() => {
  const {el,canvas,color,label,notify,metrics}=Lab;
  const storageKey='graphene-forge.reactor.drum.v1';
  const entries=[];
  let local=true;
  let selected=[];
  function valid(p) {
    const onGrid=(v,lo,hi,step)=>Number.isFinite(v)&&v>=lo&&v<=hi&&Number.isInteger((v-lo)/step);
    return p && onGrid(p.advance,0,330,30) && onGrid(p.width,30,360,30)
      && onGrid(p.halfLife,.5,10,.5) && onGrid(p.pulse,1,12,1) && onGrid(p.patch,0,11,1);
  }
  function parse(raw) {
    const obj=JSON.parse(raw);
    if(obj?.format!=='graphene-forge-1'||!Array.isArray(obj.runs)||!obj.runs.every(valid)) {
      throw Error('Expected Graphene Forge run data');
    }
    return obj.runs.map(({advance,width,halfLife,pulse,patch})=>({advance,width,halfLife,pulse,patch}));
  }
  function serialize() {
    return JSON.stringify({format:'graphene-forge-1',runs:entries},null,2);
  }
  try {
    const last=localStorage.getItem(storageKey);
    if(last)entries.push(...parse(last));
  } catch {local=false;}
  function refresh() {
    el('badge').textContent=entries.length;
    el('saveInfo').textContent=local?'Runs live in this browser. Export a copy to carry them to another device.':'Session only. Export JSON to keep these settings.';
    el('exportRuns').disabled=!entries.length;
    selected=[Math.max(0,entries.length-2),entries.length-1];
  }
  function persist() {
    if(local) {
      try {localStorage.setItem(storageKey,serialize());}
      catch {local=false;}
    }
    refresh();
  }
  window.addEventListener('storage',event=>{
    if(event.key!==storageKey || !event.newValue || !local)return;
    try {
      const incoming=parse(event.newValue);
      entries.splice(0,entries.length,...incoming);
      refresh();
      if(!el('runs').hidden)render();
    } catch {notify('Unable to read runs from the other window.');}
  });
  function add(state) {
    entries.push({...state});
    persist();
    notify('Run '+entries.length+(local?' saved.':' in memory. Export to keep it.'));
  }
  function name(i) {
    const p=entries[i];
    return 'Run '+(i+1)+' · '+p.advance+'° / pulse';
  }
  function load(i) {
    Lab.pages.reactor.restore(entries[i]);
    Lab.go('reactor');
  }
  function render() {
    const n=entries.length;
    const list=el('runList');
    list.replaceChildren();
    el('empty').hidden=n>=2;
    el('columns').replaceChildren();
    el('difference').textContent='';
    for(let i=n-1;i>=0;i--) {
      const row=document.createElement('div'), p=entries[i];
      row.className='runRow';
      row.innerHTML='<div>'+name(i)+'<small>'+p.pulse+' pulses · '+p.width+'° plume · half-life '+p.halfLife+' intervals · patch '+Physics.sectors[p.patch]+'</small></div><button class="secondary">Open run</button>';
      row.querySelector('button').onclick=()=>load(i);
      list.append(row);
    }
    if(n<2)return;
    const models=selected.map(i=>Physics.drum(entries[i]));
    const scale=Math.max(...models.flatMap(m=>[...m.heat,...m.dose]));
    models.forEach((model,k)=>{
      const p=entries[selected[k]];
      const panel=document.createElement('article');
      panel.className='panel pad';
      panel.innerHTML='<div class="between"><h2>Run '+(k?'B':'A')+'</h2><select aria-label="Run '+(k?'B':'A')+'"></select></div>'+
        '<p>'+p.pulse+' pulses · '+p.width+'° plume · half-life '+p.halfLife+' intervals</p>'+
        '<canvas aria-label="Cumulative carbon dose and residual heat by patch"></canvas>'+
        '<div class="legend"><span class="key mint">Dose</span><span class="key amber">Heat</span><span>0 – '+scale.toFixed(2)+'</span></div>'+
        '<div class="readings" id="stats'+k+'"></div>';
      const select=panel.querySelector('select');
      entries.forEach((_,i)=>select.add(new Option(name(i),i)));
      select.value=selected[k];
      select.onchange=()=>{selected[k]=Number(select.value);render();el('columns').querySelectorAll('select')[k].focus();};
      el('columns').append(panel);
      metrics('stats'+k,[['Patches reached',model.reached+' / 12'],['Peak heat now',model.peak.toFixed(2)],['Total dose',p.pulse],['Max − min dose',model.spread.toFixed(2)]]);
      const {ctx,w,h}=canvas(panel.querySelector('canvas'));
      const col=w/12;
      for(let i=0;i<12;i++){
        const x=col*(i+.5);
        for(const [offset,values,tone] of [[-.31,model.dose,color.mint],[.015,model.heat,color.amber]]){
          const bar=(h-30)*values[i]/scale;
          ctx.fillStyle=tone;
          ctx.fillRect(x+offset*col,h-22-bar,col*.29,bar);
        }
        label(ctx,Physics.sectors[i],x,h-9,color.quiet,'center',11);
      }
    });
    const delta=field=>Math.max(...models[0][field].map((v,i)=>Math.abs(v-models[1][field][i])));
    el('difference').textContent='Largest difference at the same patch · Dose '+delta('dose').toFixed(3)+' · Heat '+delta('heat').toFixed(3);
  }
  el('pairDemo').onclick=()=>{
    for(const advance of [120,150])entries.push({advance,width:30,halfLife:3,pulse:12,patch:0});
    persist();render();
  };
  el('exportRuns').onclick=()=>Lab.download('forge-runs.json',serialize(),'application/json');
  el('openRuns').onchange=async event=>{
    const f=event.target.files[0];
    if (!f)return;
    try {
      if(f.size>1000000)throw Error('File over 1 MB');
      const incoming=parse(await f.text());
      const seen=new Set(entries.map(v=>JSON.stringify(v)));
      const unique=incoming.filter(v=>!seen.has(JSON.stringify(v)));
      entries.push(...unique);
      persist();render();notify(unique.length+' new runs loaded.');
    } catch {notify('Open a valid Forge JSON export under 1 MB.');}
    finally {event.target.value='';}
  };
  refresh();
  Lab.pages.runs={add,render};
})();
