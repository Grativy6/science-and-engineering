const Lab = (() => {
  const el=id=>document.getElementById(id);
  const all=selector=>Array.from(document.querySelectorAll(selector));
  const color={mint:'#68ebcd',copper:'#e39b68',amber:'#ffc365',lilac:'#b6a3ff',blue:'#9db9e3',text:'#e7f3f4',quiet:'#98aeb6',line:'#28383f',bg:'#0b1318'};
  const font='Consolas, monospace';
  const pages={};
  let page;
  let messageTimer;
  function notify(message) {
    clearTimeout(messageTimer);
    el('notice').textContent=message;
    el('notice').hidden=false;
    messageTimer=setTimeout(()=>el('notice').hidden=true,3300);
  }
  function canvas(target) {
    const w=target.clientWidth, h=target.clientHeight;
    const dpi=Math.min(window.devicePixelRatio||1,2);
    if(target.width!==Math.round(w*dpi)||target.height!==Math.round(h*dpi)){
      target.width=Math.round(w*dpi);
      target.height=Math.round(h*dpi);
    }
    const ctx=target.getContext('2d');
    ctx.setTransform(dpi,0,0,dpi,0,0);
    ctx.clearRect(0,0,w,h);
    return {ctx,w,h};
  }
  function label(ctx,text,x,y,fill=color.quiet,align='left',fontSize=12) {
    ctx.fillStyle=fill;
    ctx.font=fontSize+'px '+font;
    ctx.textAlign=align;
    ctx.textBaseline='middle';
    ctx.fillText(text,x,y);
  }
  function line(ctx,points,stroke,width=1) {
    ctx.beginPath();
    for(const [x,y] of points) ctx.lineTo(x,y);
    ctx.strokeStyle=stroke;
    ctx.lineWidth=width;
    ctx.stroke();
  }
  function dot(ctx,x,y,r,fill) {
    ctx.beginPath();
    ctx.arc(x,y,r,0,2*Math.PI);
    ctx.fillStyle=fill;
    ctx.fill();
  }
  function meter(input) {
    input.style.setProperty('--progress',100*(input.valueAsNumber-Number(input.min))/(input.max-input.min)+'%');
  }
  function knob(parent,field,text,low,high,step,state,format,changed) {
    const wrap=document.createElement('div');
    wrap.className='knob';
    wrap.innerHTML='<label class="between" for="'+field+'">'+text+'<output for="'+field+'"></output></label>'+
      '<input type="range" id="'+field+'" min="'+low+'" max="'+high+'" step="'+step+'">';
    el(parent).append(wrap);
    const input=el(field);
    function sync() {
      input.value=state[field];
      wrap.querySelector('output').textContent=format(state[field]);
      meter(input);
    }
    input.addEventListener('input',()=>{state[field]=input.valueAsNumber;sync();changed();});
    sync();
    return sync;
  }
  function metrics(id,readings) {
    const target=el(id);
    target.replaceChildren();
    for(const [title,value] of readings) {
      const div=document.createElement('div');
      const tag=document.createElement('small');
      const detail=document.createElement('strong');
      tag.textContent=title;
      detail.textContent=value;
      div.append(tag,detail);
      target.append(div);
    }
  }
  function download(filename,content,type) {
    const link=document.createElement('a');
    const url=URL.createObjectURL(new Blob([content],{type}));
    link.href=url;
    link.download=filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
  }
  function show(id) {
    if(!Object.hasOwn(pages,id)) id='reactor';
    if(page) pages[page].pause?.();
    page=id;
    all('main > section').forEach(s=>s.hidden=s.id!==id);
    for(const b of all('[data-tab]')){
      if(b.dataset.tab===id)b.setAttribute('aria-current','page');
      else b.removeAttribute('aria-current');
    }
    pages[id].render();
  }
  function go(id) {
    if(location.hash==='#'+id) show(id);
    else location.hash=id;
    window.scrollTo(0,0);
  }
  function playback(button,slider,max,delay,set) {
    let timer;
    function update() {
      button.textContent=timer?'Ⅱ Pause':(slider.valueAsNumber===max?'▶ Replay':'▶ Play');
      meter(slider);
    }
    function pause() {
      clearInterval(timer);
      timer=null;
      update();
    }
    button.onclick=()=>{
      if(timer){pause();return;}
      if(slider.valueAsNumber===max)set(Number(slider.min));
      timer=setInterval(()=>{
        const pos=slider.valueAsNumber+1;
        set(pos);
        if(pos===max)pause();
      },delay);
      update();
    };
    slider.oninput=()=>{pause();set(slider.valueAsNumber);};
    return {pause,update};
  }
  all('[data-tab],[data-jump]').forEach(b=>b.onclick=()=>go(b.dataset.tab||b.dataset.jump));
  function notes() {
    pages[page]?.pause?.();
    el('notes').showModal();
    el('notes').scrollTop=0;
  }
  [...all('[data-help]'),el('help')].forEach(b=>b.onclick=notes);
  el('dismiss').onclick=()=>el('notes').close();
  el('notes').onclick=e=>{
    const dialog=el('notes');
    if(e.target!==dialog)return;
    const rect=dialog.getBoundingClientRect();
    if(e.clientX<rect.left || e.clientX>rect.right || e.clientY<rect.top || e.clientY>rect.bottom)dialog.close();
  };
  window.addEventListener('hashchange',()=>{
    show(location.hash.slice(1));
    window.scrollTo(0,0);
  });
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pages[page]?.pause?.();});
  window.addEventListener('DOMContentLoaded',()=>{
    show(location.hash.slice(1));
    const watch=new ResizeObserver(()=>pages[page]?.render());
    watch.observe(document.querySelector('main'));
  });
  return {el,all,color,font,canvas,label,line,dot,knob,meter,metrics,download,notify,playback,go,pages};
})();
