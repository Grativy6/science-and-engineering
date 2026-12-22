(() => {
  const {el, canvas, color, label, line, dot, knob, playback}=Lab;
  const {sectors}=Physics;
  const initial={advance:150, width:30, halfLife:3, pulse:12, patch:0};
  const state={...initial};
  const deg=Math.PI/180;
  const target=el('drum');
  const timeline=el('pulse');
  let model, radius=1, phase=0, animation=0;
  const controls=[
    knob('drumKnobs','advance','Advance per pulse',0,330,30,state,v=>v+'°',adjust),
    knob('drumKnobs','width','Plume footprint',30,360,30,state,v=>v===360?'Uniform · 360°':v+'°',adjust),
    knob('drumKnobs','halfLife','Heat half-life',.5,10,.5,state,v=>v+' intervals',adjust)
  ];
  const player=playback(el('drumPlay'),timeline,12,900,setPulse);
  for(const letter of sectors)el('patch').add(new Option('Patch '+letter,el('patch').length));
  el('next').onclick=()=>{player.pause();setPulse(state.pulse%12+1);};
  el('patch').onchange=()=>{state.patch=Number(el('patch').value);render();};
  el('reset').onclick=()=>restore(initial);
  el('saveRun').onclick=()=>{pause();Lab.pages.runs.add(state);};

  function pause() {
    player.pause();
    cancelAnimationFrame(animation);
    if(model)phase=model.offset;
    if(!el('reactor').hidden&&model)drawChamber();
  }
  function adjust() {
    player.pause();
    render();
  }
  function restore(settings) {
    player.pause();
    Object.assign(state,settings);
    controls.forEach(sync=>sync());
    if(!el('reactor').hidden)render();
  }
  function setPulse(p) {
    const was=state.pulse;
    state.pulse=p;
    const tween=p===was+1 && state.advance>0 && !matchMedia('(prefers-reduced-motion: reduce)').matches;
    render(tween);
  }
  function render(tween=false) {
    cancelAnimationFrame(animation);
    model=Physics.drum(state);
    timeline.value=state.pulse;
    el('patch').value=state.patch;
    player.update();
    el('pulseLabel').textContent='PULSE '+String(state.pulse).padStart(2,'0')+' / 12';
    el('touched').textContent=model.reached+' / 12';
    el('peak').textContent=model.peak.toFixed(2)+' rel.';
    el('patchDose').textContent='Dose '+model.dose[state.patch].toFixed(2);
    el('patchHeat').textContent='Heat '+model.heat[state.patch].toFixed(2);
    drawHistory();
    if(!tween) {
      phase=model.offset;
      drawChamber();
      return;
    }
    const started=performance.now();
    function advance(now) {
      const u=Math.max(0,Math.min(1,(now-started)/420));
      phase=model.offset-state.advance*(1-u*u*(3-2*u));
      drawChamber(u===1);
      if(u<1)animation=requestAnimationFrame(advance);
    }
    animation=requestAnimationFrame(advance);
  }

  function drawChamber(flash=true) {
    const {ctx,w,h}=canvas(target);
    if(!w||!h)return;
    const R=radius=Math.min(w*.439,h*.445);
    const cx=w/2,cy=h/2;
    const tau=2*Math.PI;
    const pos=(angle,r)=>[Math.sin(angle)*R*r,-Math.cos(angle)*R*r];
    const arc=(r,a,b,c,size)=>{
      ctx.strokeStyle=c;
      ctx.lineWidth=size;
      ctx.beginPath();ctx.arc(0,0,R*r,a-Math.PI/2,b-Math.PI/2);ctx.stroke();
    };
    const glow=(x,y,r,inner,outer)=>{
      const grad=ctx.createRadialGradient(x,y,0,x,y,r);
      grad.addColorStop(0,inner);
      grad.addColorStop(1,outer);
      dot(ctx,x,y,r,grad);
    };
    // Fine bench grid and sight lines through the stationary service column.
    ctx.translate(cx,cy);
    for(let x=0;x<w/2;x+=24)for(let y=0;y<h/2;y+=24){
      for(const sx of [-1,1])for(const sy of [-1,1])dot(ctx,sx*x,sy*y,.75,'#38505864');
    }
    line(ctx,[[-cx,0],[cx,0]],'#24383e');
    line(ctx,[[0,-cy],[0,cy]],'#24383e');
    dot(ctx,0,0,R*1.005,'#091116');
    const steel=ctx.createLinearGradient(-R,-R,R,R);
    ['#28373b','#819198','#1b272e','#455861','#10191e','#70848c','#222f35'].forEach((c,i)=>steel.addColorStop(i/6,c));
    arc(.98,0,tau,steel,R*.045);
    arc(.936,0,tau,'#1c3036',R*.03);
    arc(.921,0,tau,'#53747e',.85);
    arc(.951,0,tau,'#081014',1.3);
    for(let i=0;i<72;i++){
      const a=i*tau/72;
      line(ctx,[pos(a,1.018),pos(a,i%6===0?1.074:1.041)],i%6===0?'#93adb5':'#46616a',i%6===0?1.6:1);
    }
    for(let i=0;i<12;i++){
      const [x,y]=pos((i+.5)*30*deg,.98);
      dot(ctx,x,y,Math.max(2,R*.013),'#121e23');
      dot(ctx,x-.5,y-.5,Math.max(1,R*.007),'#61737b');
    }
    // The copper sectors move beneath a beam fixed at twelve o'clock.
    const copper=ctx.createLinearGradient(-R*.9,-R*.58,R*.83,R*.75);
    ['#7d462e','#f9c393','#c27449','#a65a36','#f0a16e','#7a4028'].forEach((c,i)=>copper.addColorStop(i/5,c));
    const maxDose=Math.max(...model.dose);
    for(let i=0;i<12;i++){
      const a=(i*30-phase)*deg;
      const lo=a-14.35*deg,hi=a+14.35*deg;
      const hot=model.heat[i];
      arc(.84,lo,hi,copper,R*.115);
      arc(.895,lo,hi,'#ffd6aa99',1.5);
      arc(.787,lo,hi,'#593a2a',2);
      if(hot>0){
        ctx.globalAlpha=Math.min(.97,hot);
        arc(.914,lo,hi,'#ff994c',R*.041);
        ctx.globalAlpha=1;
      }
      const selected=i===state.patch;
      if(selected) {
        arc(.84,lo,hi,'#ffe3bb',R*.115);
        arc(1.052,lo+.045,hi-.045,color.mint,2.3);
        dot(ctx,...pos(a,1.052),4.3,color.mint);
      }
      const [x,y]=pos(a,.84);
      ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#1b1611';
      ctx.font='bold '+Math.max(11,R*.072)+'px '+Lab.font;
      ctx.fillText(sectors[i],x,y);
      arc(.749,lo,hi,'#1b3138',R*.032);
      if(model.dose[i]>0) {
        const q=model.dose[i]/maxDose;
        arc(.749,lo,hi,color.mint,R*.035);
        arc(.722-.041*q,lo,hi,'#47d5bc7d',R*.082*q);
      }
    }
    for(const r of [.36,.52,.65])arc(r,0,tau,'#26383e',.8);
    if(flash) {
      const half=state.width/2*deg;
      const beam=ctx.createRadialGradient(0,0,R*.14,0,0,R*.73);
      beam.addColorStop(0,'#9effef88');beam.addColorStop(.48,'#30c7b83d');beam.addColorStop(1,'#63e9d10b');
      ctx.fillStyle=beam;ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,R*.73,-Math.PI/2-half,-Math.PI/2+half);ctx.closePath();ctx.fill();
      if(state.width<360)for(const sign of [-1,1])line(ctx,[pos(half*sign,.21),pos(half*sign,.72)],'#81f7d496');
      for(let i=1;i<=155;i++){
        const a=(((i*107+state.pulse*53)%157)/157*2-1)*half;
        const distance=.19+.54*((i*47+state.pulse*11)%163)/163;
        const [x,y]=pos(a,distance);
        line(ctx,[[x,y],pos(a,distance+.008+(i%6)/260)],i%4?'#85f7ea60':'#ffdfb9c9',.7+i%3*.4);
      }
    }
    // End view of the fixed hub, electrode tips and a stylized arc.
    glow(0,0,R*.48,'#45dbd32a','#45dbd300');
    dot(ctx,0,0,R*.223,'#070e12');
    arc(.223,0,tau,steel,R*.032);
    arc(.18,0,tau,'#43565e',1.5);
    for(const side of [-1,1]){
      ctx.save();ctx.scale(side,1);
      ctx.fillStyle=steel;ctx.fillRect(R*.065,-R*.047,R*.185,R*.094);
      ctx.fillStyle='#bb8054';ctx.fillRect(R*.058,-R*.04,R*.055,R*.08);
      ctx.fillStyle='#f4cc99';ctx.fillRect(R*.053,-R*.03,R*.016,R*.06);
      ctx.restore();
    }
    for(const sign of [-1,1])for(const j of [-1,0,1])dot(ctx,j*.066*R,sign*.127*R,Math.max(1.8,.013*R),j===0?'#74c3bf':'#55747f');
    glow(0,0,R*.134,flash?'#80fdffdd':'#6bf1f348','#7bf5ff00');
    line(ctx,[[-.056,0],[-.03,.01],[-.02,-.018],[.009,.012],[.025,-.008],[.055,0]].map(([x,y])=>[R*x,R*y]),'#e3ffff',2.4);
    if(w>R*2.15+202) {
      const start=-w/2+19, right=w/2-19;
      const callout=(a,r,side,txt,dy,c)=>{
        const [x,y]=pos(a*deg,r);
        const x2=side<0?start:right;
        const y2=y+dy;
        dot(ctx,x,y,2,c);
        line(ctx,[[x,y],[x+side*28,y2],[x2,y2]],'#6d89949c');
        label(ctx,txt,x2,y2-11,c,side<0?'left':'right',11);
      };
      callout(0,.52,-1,'CARBON FLUX',-39,color.mint);
      callout(239,.215,-1,'FIXED CORE',43,'#b2c7cf');
      callout(61,.842,1,'COLLECTOR',-46,color.copper);
      callout(128,.936,1,'COOLING',38,'#b2c7cf');
    }
    target.setAttribute('aria-label','Pulse '+state.pulse+'. '+model.reached+' patches hit. Tracking patch '+sectors[state.patch]+'.');
  }
  target.addEventListener('click',event=>{
    const box=target.getBoundingClientRect();
    const x=event.clientX-box.left-box.width/2,y=event.clientY-box.top-box.height/2;
    const distance=Math.hypot(x,y)/radius;
    if(distance<.6||distance>1.09)return;
    state.patch=(Math.round((Math.atan2(x,-y)/deg+phase)/30)+12)%12;
    adjust();
  });
  function drawHistory() {
    const {ctx,w,h}=canvas(el('history'));
    const gap=(w-4)/12, base=h-23;
    const fieldHeight=h-37;
    const top=Math.max(1,...model.history.map(step=>step.heat[state.patch]));
    const y=val=>base-val/top*fieldHeight;
    const path=[];
    for(let i=0;i<12;i++) {
      const x=2+(i+.5)*gap;
      const step=model.history[i];
      ctx.fillStyle='#22343b';
      ctx.fillRect(x-gap*.27,y(top),gap*.54,fieldHeight);
      if(step){
        ctx.fillStyle='#389b88';
        ctx.fillRect(x-gap*.27,y(step.hits[state.patch]),gap*.54,base-y(step.hits[state.patch]));
        path.push([x,y(step.heat[state.patch])]);
      }
      label(ctx,i+1,x,base+14,i+1===state.pulse?color.text:color.quiet,'center',11);
    }
    line(ctx,path,color.amber,1.9);
    for (const xy of path)dot(ctx,...xy,2.7,color.amber);
  }
  Lab.pages.reactor={render,pause,restore};
})();
