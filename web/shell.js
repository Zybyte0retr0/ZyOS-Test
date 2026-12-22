const Z = (() => {
  const $ = id=>document.getElementById(id);
  const apps = Object.freeze({
    files:'Arquivos',web:'Navegador',term:'Terminal',code:'Código',notes:'Notas',
    settings:'Configurações',system:'Sistema',tools:'Toolkit',security:'Segurança'
  });
  const shortcuts = ['files','web','code','term','notes'];
  const pins = ['files','web','term','code','notes','settings'];
  const appKeys = ['menu','term','notes','files','system','security','tools','code','settings','power'];
  const windows = new Map(), factories = new Map(), order = [];
  const register=(id,factory)=>{
    if(!Object.hasOwn(apps,id) || factories.has(id)) throw new Error('Verifique o registro de '+id);
    factories.set(id,factory);
  };
  const normalize = s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
  const icon = id=>Object.hasOwn(apps,id) || id==='power' || id==='atom'
      ? '<svg class="icon" aria-hidden="true" viewBox="0 0 40 40"><use href="#core-i-'+id+'"/></svg>' : '';
  function button(name,fn,image) {
    const el=document.createElement('button');
    if(image) el.innerHTML=icon(image);
    el.append(name);
    el.onclick=fn;
    return el;
  }
  let toastTimer;
  function notify(text) {
    $('toast').textContent=String(text);
    $('toast').hidden=false;
    clearTimeout(toastTimer);
    toastTimer=setTimeout(()=>$('toast').hidden=true,3700);
  }
  const initialKey='zyos.web.prefs.v1';
  const state={theme:'tactical',profiles:{},personal:false,fit:'cover',grid:false,clock:true,
               icons:true,background:true,opaque:false};
  let saved=true, photoURL='', imageBusy=false;
  const example=$('landscape').getAttribute('src');
  const color=c=>typeof c==='string' && /^#[0-9a-f]{6}$/i.test(c);
  const preset=id=>themes.find(t=>normalize(t.name)===id);
  function loadPreferences() {
    let obj;
    try { obj=JSON.parse(localStorage.getItem(initialKey)); }
    catch { saved=false; }
    if(!obj || typeof obj!=='object') return;
    if(preset(obj.theme)) state.theme=obj.theme;
    if(['cover','contain','fill'].includes(obj.fit)) state.fit=obj.fit;
    for(const k of Object.keys(state)) if(typeof state[k]==='boolean' && typeof obj[k]==='boolean') state[k]=obj[k];
    for(const p of themes) {
      const k=normalize(p.name), source=obj.profiles?.[k];
      if(source && color(source.primary) && color(source.secondary) && color(source.background) &&
         Number.isInteger(source.glass) && source.glass>=0 && source.glass<=60) {
        const {primary,secondary,background,glass}=source;
        state.profiles[k]={...p,primary,secondary,background,glass};
      }
    }
  }
  function savePreferences() {
    try { localStorage.setItem(initialKey,JSON.stringify(state)); saved=true; }
    catch { saved=false; notify('Preferências temporárias. Não foi possível salvar neste navegador.'); }
    const text=$('saveState');
    if(text) text.textContent=saved?'Preferências salvas':'Preferências temporárias';
  }
  const profile=id=>state.profiles[id]||preset(id);
  let colorKey='';
  function apply(persist=true) {
    const p=profile(state.theme), root=document.documentElement.style;
    root.setProperty('--accent',p.primary);
    root.setProperty('--secondary',p.secondary);
    root.setProperty('--bg',p.background);
    root.setProperty('--alpha',state.opaque?1:1-p.glass/100);
    const [r,g,b]=p.primary.slice(1).match(/../g).map(x=>parseInt(x,16));
    root.setProperty('--button-text',(299*r+587*g+114*b)>132000?'#0b0d12':'#ffffff');
    const next=p.primary+p.secondary+p.background;
    if(colorKey!==next) {
      paintWaves($('waves'),p);
      if(colorKey) {
        $('waves').classList.remove('changing');
        void $('waves').offsetWidth;
        $('waves').classList.add('changing');
      }
      colorKey=next;
    }
    $('landscape').style.objectFit=state.fit;
    $('landscape').hidden=!state.background || !state.personal;
    $('waves').hidden=!state.background || state.personal;
    $('desktop').classList.toggle('with-grid',state.grid && !state.personal);
    $('clock').hidden=!state.clock;
    $('shortcuts').hidden=!state.icons;
    if(persist) savePreferences();
  }
  function theme(id) {
    id=normalize(String(id));
    if(!preset(id)) return false;
    state.theme=id;
    apply();
    windows.get('settings')?.api.refresh?.();
    return true;
  }
  function displayImage(blob) {
    if(photoURL) URL.revokeObjectURL(photoURL);
    photoURL=blob?URL.createObjectURL(blob):'';
    $('landscape').src=photoURL||example;
  }
  const clamp=(v,low,high)=>Math.max(low,Math.min(v,high));
  const desktop=()=>$('windows').getBoundingClientRect();
  function layout(w) {
    const {width:W,height:H}=desktop();
    const snapped=!!w.mode, max=w.mode==='max';
    const width=snapped?(max?W:W/2):clamp(w.rect.width,Math.min(W,360),W);
    const height=snapped?H:clamp(w.rect.height,Math.min(H,240),H);
    const left=snapped?(w.mode==='right'?W/2:0):clamp(w.rect.x,0,W-width);
    const top=snapped?0:clamp(w.rect.y,0,H-height);
    Object.assign(w.el.style,{left:left+'px',top:top+'px',height:height+'px',width:width+'px'});
    w.el.classList.toggle('snapped',snapped);
    w.el.classList.toggle('maximized',max);
    const b=w.el.querySelector('.maximize');
    b.title=snapped?'Restaurar':'Maximizar';
    b.setAttribute('aria-label',b.title);
    b.innerHTML=snapped?controlSVG('M5 1h10v10h-3M1 5h10v10H1Z'):controlSVG('M2 2h12v12H2z');
  }
  function snap(w,mode) {
    w.mode=mode;
    layout(w);
  }
  function track(el,w,edge) {
    el.addEventListener('pointerdown',e=>{
      if(e.button!==0 || e.target.closest('button') || (edge && w.mode)) return;
      const origin=w.el.getBoundingClientRect(), id=e.pointerId;
      let startX=e.clientX,startY=e.clientY,moved=false;
      el.setPointerCapture(id);
      el.onpointermove=ev=>{
        if(ev.pointerId!==id) return;
        let dx=ev.clientX-startX, dy=ev.clientY-startY;
        if(!moved && Math.abs(dx)+Math.abs(dy)<4) return;
        moved=true;
        if(!edge) {
          if(w.mode) {
            w.mode='';
            origin.x=startX-w.rect.width*(startX-origin.x)/origin.width;
            origin.y=startY-20;
          }
          w.rect.x=origin.x+dx; w.rect.y=origin.y+dy;
        } else {
          const {width:W,height:H}=desktop();
          let {x,y,width,height}=origin;
          if(edge.includes('s')) height=clamp(height+dy,240,H-y);
          if(edge.includes('e')) width=clamp(width+dx,360,W-x);
          if(edge==='n') { dy=clamp(dy,-y,height-240); y+=dy; height-=dy; }
          if(edge==='w') { dx=clamp(dx,-x,width-360); x+=dx; width-=dx; }
          w.rect={x,y,width,height};
        }
        layout(w);
      };
      el.onlostpointercapture=()=>{el.onpointermove=el.onpointerup=null;};
      el.onpointerup=ev=>{
        if(edge || !moved) return;
        const {x,y}=w.el.getBoundingClientRect();
        Object.assign(w.rect,{x,y});
        if(ev.clientX<=8) snap(w,'left');
        else if(ev.clientX>=innerWidth-8) snap(w,'right');
        else if(ev.clientY<=8) snap(w,'max');
      };
    });
  }
  const topWindow=()=>order.length?windows.get(order[order.length-1]):undefined;
  function sync() {
    const top=topWindow();
    for(const [id,w] of windows) {
      const active=top===w;
      if(w.active!==active) {
        w.active=active;
        w.el.classList.toggle('active',active);
        w.api.active?.(active);
      }
      w.el.style.zIndex=String(order.indexOf(id)+1);
    }
    for(const el of $('pins').querySelectorAll('[data-task]')) {
      const w=windows.get(el.dataset.task);
      el.classList.toggle('running',!!w);
      el.classList.toggle('min',!!w?.minimized);
      el.setAttribute('aria-pressed',String(!!w?.active));
      el.title=apps[el.dataset.task]+(w?w.minimized?' · Minimizado':w.active?' · Ativo':' · Aberto':'');
    }
  }
  function focusFirst(w) {
    if(!w) { $('start').focus({preventScroll:true}); return; }
    if(w.api.focus) w.api.focus();
    else (w.body.querySelector('input:not([type=hidden],[disabled]),textarea:not([disabled]),button:not([disabled]),[tabindex="0"]')||w.el).focus({preventScroll:true});
  }
  function lower(id) {
    const i=order.indexOf(id);
    if(i>=0) order.splice(i,1);
  }
  function focus(w,first=false) {
    if(!w || !windows.has(w.id)) return;
    lower(w.id);
    order.push(w.id);
    clearTimeout(w.timer);
    w.el.hidden=false;
    w.el.inert=false;
    w.el.classList.remove('going');
    w.minimized=false;
    sync();
    if(first) focusFirst(w);
  }
  function minimize(w) {
    if(w.minimized) return;
    lower(w.id);
    w.minimized=true;
    w.el.inert=true;
    w.el.classList.add('going');
    if(matchMedia('(prefers-reduced-motion: reduce)').matches) w.el.hidden=true;
    else w.timer=setTimeout(()=>w.el.hidden=true,135);
    sync();
    focusFirst(topWindow());
  }
  function pin(id) {
    const el=button('',()=>{const w=windows.get(id); if(w?.active) minimize(w); else open(id);},id);
    el.dataset.task=id;
    el.title=apps[id];
    el.setAttribute('aria-label',apps[id]);
    $('pins').append(el);
  }
  function dispose(w) {
    lower(w.id);
    clearTimeout(w.timer);
    w.api.close?.();
    w.el.remove();
    windows.delete(w.id);
    if(!pins.includes(w.id)) $('pins').querySelector('[data-task="'+w.id+'"]')?.remove();
    sync();
  }
  async function canClose(w) {
    await w.ready;
    return (await w.api.beforeClose?.())!==false;
  }
  async function close(id) {
    const w=windows.get(id);
    if(!w || w.closing) return false;
    w.closing=true;
    try {
      if(!await canClose(w)) return false;
      dispose(w);
      focusFirst(topWindow());
      return true;
    } catch(error) { notify(error.message); return false; }
    finally { w.closing=false; }
  }
  function controlSVG(path) {
    return '<svg width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="'+path+'"/></svg>';
  }
  function create(id,params) {
    const el=document.createElement('section'), title=document.createElement('div');
    el.className='window glass'; el.tabIndex=-1;
    el.dataset.id=id;
    el.setAttribute('aria-label',apps[id]);
    title.className='titlebar';
    title.innerHTML=icon(id)+'<span class="caption">'+apps[id]+'</span><div class="controls"></div>';
    const body=document.createElement('div');
    body.className='body';
    el.append(title,body);
    const {width,height}=desktop(), delta=windows.size%4*20;
    const x=(width-768)/2+(id==='settings'?34:0)+delta;
    const y=(height-506)/2+(id==='settings'?25:-24)+delta;
    const w={el,body,id,mode:'',minimized:false,rect:{width:768,height:506,x,y},api:{}};
    const toggle=()=>snap(w,w.mode?'':'max');
    function control(name,label,fn,path) {
      const b=button('',fn);
      b.title=label; b.setAttribute('aria-label',label);
      b.className=name; b.innerHTML=controlSVG(path);
      title.lastChild.append(b);
    }
    control('minimize','Minimizar',()=>minimize(w),'M2 10h12');
    control('maximize','Maximizar',toggle,'');
    control('close','Fechar',()=>close(id),'M2 2l12 12M14 2L2 14');
    title.ondblclick=e=>{if(!e.target.closest('button')) toggle();};
    title.oncontextmenu=e=>{
      e.preventDefault();
      popup(e.clientX,e.clientY,[
        ['Encaixar à esquerda',()=>snap(w,'left')],['Encaixar à direita',()=>snap(w,'right')],
        [w.mode?'Restaurar':'Maximizar',toggle],['Minimizar',()=>minimize(w)],['Fechar',()=>close(id)]
      ]);
    };
    el.onpointerdown=()=>{if(!w.active) focus(w);};
    el.onfocusin=()=>{if(!w.active && !w.minimized) focus(w);};
    track(title,w);
    for(const edge of ['n','s','e','w','se']) {
      const h=document.createElement('div');
      h.className='edge'; h.dataset.edge=edge;
      el.append(h); track(h,w,edge);
    }
    windows.set(id,w);
    $('windows').append(el);
    if(!pins.includes(id)) pin(id);
    layout(w);
    w.ready=Promise.resolve().then(()=>factories.get(id)(body,params)).then(api=>{
      w.api=api||{};
      w.api.active?.(!!w.active);
    }).catch(err=>{
      body.textContent='Não foi possível abrir o aplicativo. '+err.message;
      console.error(err);
    });
    return w;
  }
  async function open(id,params) {
    if(!factories.has(id) || $('session').inert) return;
    menu(false);
    $('context').hidden=true;
    const existing=windows.get(id), w=existing||create(id,params);
    focus(w);
    await w.ready;
    if(existing && params!==undefined) await w.api.open?.(params);
    if(w.active && $('menu').hidden) focusFirst(w);
    return w;
  }
  function popup(x,y,actions) {
    const el=$('context');
    el.replaceChildren();
    menu(false);
    for(const [name,doIt,img] of actions) el.append(button(name,()=>{el.hidden=true; doIt();},img));
    el.hidden=false;
    el.style.left=clamp(x,0,innerWidth-el.offsetWidth)+'px';
    el.style.top=clamp(y,0,desktop().height-el.offsetHeight)+'px';
    el.firstChild.focus({preventScroll:true});
  }
  let current=0;
  function search() {
    const q=normalize($('search').value.trim()), g=$('grid');
    $('resultLabel').textContent=q?'Resultados':'Fixados';
    g.replaceChildren(); current=0;
    for(const [id,name] of Object.entries(apps)) {
      if(!normalize(name).includes(q)) continue;
      const b=button(name,()=>open(id),id);
      b.dataset.app=id;
      b.onmouseenter=b.onfocus=()=>select([...g.children].indexOf(b));
      g.append(b);
    }
    if(!g.childElementCount) {
      const n=document.createElement('p');
      n.textContent='Nenhum aplicativo encontrado.';
      g.append(n);
    } else select(0);
  }
  function select(index) {
    const nodes=$('grid').querySelectorAll('button');
    if(!nodes.length) return;
    current=clamp(index,0,nodes.length-1);
    nodes.forEach((b,i)=>b.classList.toggle('match',i===current));
    nodes[current].scrollIntoView({block:'nearest'});
  }
  function menu(show) {
    $('menu').hidden=!show;
    $('start').setAttribute('aria-expanded',String(show));
    if(show) {
      $('context').hidden=true;
      $('search').value='';
      search();
      $('search').focus();
    }
  }
  function power(cmd) {
    menu(false);
    if(cmd==='shutdown' || cmd==='reboot') return end(cmd);
    $('energy').showModal();
  }
  let stopping=false;
  async function end(cmd) {
    if(stopping || imageBusy) return notify('Aguarde o fim do salvamento.');
    stopping=true;
    $('energy').close();
    try {
      for(const w of [...windows.values()]) {
        if(!await canClose(w)) { focus(w,true); return; }
      }
      for(const w of [...windows.values()]) dispose(w);
      $('session').inert=true;
      if(cmd==='reboot') location.reload();
      else { $('session').hidden=true; $('off').hidden=false; $('restart').focus(); }
    } catch(err) { notify(err.message); }
    finally { stopping=false; }
  }
  function cycle() {
    const recent=[...windows.keys()].sort((a,b)=>order.indexOf(b)-order.indexOf(a));
    if(!recent.length) return notify('Nenhuma janela aberta.');
    if(recent.length>1) recent.push(recent.shift());
    popup((innerWidth-210)/2,desktop().height/3,recent.map(id=>[apps[id],()=>open(id),id]));
  }
  function keyboard(e) {
    if(!$('boot').hidden) { if(['Escape','Enter'].includes(e.key)) $('skip').click(); return; }
    if($('session').inert || document.querySelector('dialog[open]')) return;
    const k=e.key, w=topWindow();
    if(k==='Escape') {
      if(!$('menu').hidden) { menu(false); $('start').focus(); }
      else if(!$('context').hidden) { $('context').hidden=true; focusFirst(w); }
      else if(w && !e.defaultPrevented) {
        w.api.key?.(e);
        if(!e.defaultPrevented) close(w.id);
      }
    } else if(e.ctrlKey && k==='`') cycle();
    else if(k==='F1') menu($('menu').hidden);
    else if(!$('menu').hidden && (e.target===$('search') || e.target.closest('#grid'))) {
      if(k==='Enter') $('grid').querySelector('.match')?.click();
      else if(k==='ArrowDown' || k==='ArrowUp') select(current+(k==='ArrowDown'?3:-3));
      else if((k==='ArrowLeft'||k==='ArrowRight') && !$('search').value) select(current+(k==='ArrowRight'?1:-1));
      else return;
    } else if(!e.ctrlKey && !e.altKey && /^F([2-9]|10)$/.test(k)) {
      const id=appKeys[Number(k.slice(1))-1];
      if(id==='power') power(); else open(id);
    } else if(w && e.altKey && k.startsWith('Arrow')) {
      snap(w,({ArrowLeft:'left',ArrowRight:'right',ArrowUp:'max',ArrowDown:''})[k]);
    } else if(w && w.el.contains(e.target) && !e.defaultPrevented) {
      w.api.key?.(e);
      return;
    } else return;
    e.preventDefault();
  }
  function storageStatus() {
    const temp=!ZyFS.persistent;
    $('mount').textContent=temp?'Sessão temporária':'IndexedDB';
    $('sessionKind').textContent=temp?'Sessão temporária':'Volume local · IndexedDB';
    $('volume').textContent=temp?'Temporário':'Local';
    $('volume').classList.toggle('temp',temp);
  }
  function start() {
    loadPreferences();
    apply(false);
    for(const id of shortcuts) {
      const b=button(apps[id],()=>open(id),id);
      b.dataset.app=id;
      $('shortcuts').append(b);
    }
    pins.forEach(pin);
    $('start').onclick=()=>menu($('menu').hidden);
    $('search').oninput=search;
    $('power').onclick=()=>power();
    $('cancelPower').onclick=()=>$('energy').close();
    $('shutdown').onclick=()=>power('shutdown');
    $('reboot').onclick=()=>power('reboot');
    $('restart').onclick=()=>location.reload();
    $('brand').onclick=()=>open('settings',{page:'about'});
    $('volume').onclick=()=>open('system');
    $('switcher').onclick=cycle;
    $('showDesktop').onclick=()=>{
      if(topWindow()) for(const w of windows.values()) minimize(w);
      else for(const w of windows.values()) focus(w);
    };
    $('desktop').oncontextmenu=e=>{
      e.preventDefault();
      popup(e.clientX,e.clientY,[
        ['Personalização',()=>open('settings',{page:'style'}),'settings'],
        ['Papel de parede',()=>open('settings',{page:'wall'})],
        ['Arquivos',()=>open('files'),'files'],
        ['Terminal',()=>open('term'),'term']
      ]);
    };
    document.addEventListener('pointerdown',e=>{
      if(!e.target.closest('#menu,#start')) menu(false);
      if(!e.target.closest('#context')) $('context').hidden=true;
    },true);
    document.addEventListener('keydown',keyboard);
    window.addEventListener('resize',()=>{
      for(const w of windows.values()) layout(w);
      $('context').hidden=true;
    });
    const tick=()=>$('clock').textContent=new Date().toLocaleTimeString('pt-BR');
    tick();
    setInterval(()=>{if(state.clock&&!document.hidden&&!$('session').hidden) tick();},1000);
    const stage=dial(), fast=matchMedia('(prefers-reduced-motion: reduce)').matches;
    let done=false;
    function finish() {
      if(done) return;
      done=true;
      $('boot').hidden=true;
      $('session').inert=false;
      if(ZyFS.problem) notify(ZyFS.problem+' Sessão temporária. Exporte seus documentos.');
    }
    stage(1);
    $('skip').onclick=finish;
    const wait=ms=>new Promise(resolve=>setTimeout(resolve,fast?0:ms));
    Promise.all([ZyFS.ready,wait(460)]).then(async()=>{
      storageStatus();
      stage(2);
      try { displayImage(await ZyFS.loadImage()); }
      catch { notify('Não foi possível carregar a imagem pessoal.'); }
      await wait(430);
      stage(3);
      await wait(440);
      finish();
    });
  }
  register('settings',(body,params={})=>{
    const pages={style:'Personalização',system:'Sistema',games:'Jogos',about:'Sobre o Sistema',wall:'Papel de parede'};
    body.innerHTML='<div class="cfg"><aside class="sidebar"><h2>ZyOS</h2><span>CEZBYTE</span><nav></nav><small id="saveState"></small></aside><section class="preferences"></section></div>';
    const panel=body.querySelector('.preferences'), nav=body.querySelector('nav');
    $('saveState').textContent=saved?'Preferências locais':'Preferências temporárias';
    let page='style';
    function item(tag,name,text='') {
      const el=document.createElement(tag);
      el.className=name;
      el.textContent=text;
      return el;
    }
    function toggle(key,label) {
      const line=item('label','setting',label), check=item('input','');
      check.type='checkbox'; check.id=key; check.checked=state[key];
      check.onchange=()=>{state[key]=check.checked; apply();};
      line.append(check);
      return line;
    }
    function customize() {
      const cards=item('div','themes');
      for(const t of themes) {
        const id=normalize(t.name), v=profile(id);
        const card=button(t.name,()=>{theme(id); panel.querySelector('[data-theme="'+id+'"]').focus();});
        card.dataset.theme=id;
        card.setAttribute('aria-pressed',String(state.theme===id));
        const tile=item('span','swatch');
        tile.style.background=v.background;
        tile.innerHTML='<svg viewBox="0 0 84 46" fill="none" stroke-width="2.5"><path d="M3 5Q42 44 81 4"/><path d="M3 10Q42 54 81 20"/></svg>';
        const paths=tile.querySelectorAll('path');
        paths[0].setAttribute('stroke',v.primary); paths[1].setAttribute('stroke',v.secondary);
        card.prepend(tile);
        cards.append(card);
      }
      const row=item('div','colors');
      const v={...profile(state.theme)};
      let active;
      for(const [key,label] of [['primary','Primária'],['secondary','Secundária'],['background','Fundo']]) {
        const group=item('label','',label), sw=item('span',''), c=item('input',''), hex=item('input','');
        c.type='color'; c.value=v[key]; c.setAttribute('aria-label',label);
        hex.value=v[key].toUpperCase(); hex.maxLength=7; hex.spellcheck=false;
        hex.setAttribute('aria-label',label+' em HEX');
        c.onfocus=hex.onfocus=()=>{
          active=c;
          for(const node of row.children) node.classList.toggle('current',node===group);
        };
        c.oninput=()=>{
          hex.value=c.value.toUpperCase();
          v[key]=c.value;
          state.profiles[state.theme]=v;
          apply();
          const current=cards.querySelector('[aria-pressed=true] .swatch');
          current.style.background=v.background;
          current.querySelector('path').setAttribute('stroke',v.primary);
          current.querySelector('path:last-child').setAttribute('stroke',v.secondary);
        };
        hex.onchange=()=>{
          const value=hex.value.startsWith('#')?hex.value:'#'+hex.value;
          if(color(value)) { c.value=value; c.oninput(); }
          else { hex.value=v[key].toUpperCase(); notify('Digite seis dígitos hexadecimais.'); }
        };
        hex.onkeydown=e=>{if(e.key==='Enter') hex.blur();};
        if(!active) { active=c; group.classList.add('current'); }
        sw.append(c,hex); group.append(sw); row.append(group);
      }
      const chips=item('div','chips');
      for(const hue of ['#ffce32','#fc354d','#ff802b','#bc9afe','#529aff','#57dec8','#e7f1ff','#263553','#11131f','#040507']) {
        const chip=button('',()=>{active.value=hue;active.oninput();});
        chip.title='Usar '+hue;
        chip.setAttribute('aria-label',chip.title);
        chip.style.background=hue;
        chips.append(chip);
      }
      const slider=item('label','setting','Transparência'), range=item('input',''), n=item('span','',v.glass+'%');
      range.type='range'; range.id='glass'; range.max=60; range.value=v.glass;
      range.setAttribute('aria-label','Transparência');
      range.oninput=()=>{
        v.glass=Number(range.value);
        n.textContent=v.glass+'%';
        state.profiles[state.theme]=v;
        state.opaque=false; $('opaque').checked=false;
        apply();
      };
      slider.append(range,n);
      const actions=item('div','actions');
      actions.append(toggle('opaque','Modo opaco'),button('Restaurar',()=>{
        delete state.profiles[state.theme]; state.opaque=false; apply(); show('style');
      }));
      panel.append(cards,row,chips,slider,actions,item('small','','Selecione uma cor ou edite seu código HEX.'));
    }
    function wallpaper() {
      const choices=item('div','choices');
      const choose=personal=>{
        state.personal=personal; state.background=true;
        apply(); show('wall'); $(personal?'personal':'builtin').focus();
      };
      const builtin=button('Do sistema [S]',()=>choose(false)), personal=button('Minha imagem [M]',()=>choose(true));
      builtin.id='builtin'; personal.id='personal';
      builtin.setAttribute('aria-pressed',String(!state.personal && state.background));
      personal.setAttribute('aria-pressed',String(state.personal && state.background));
      const picture=item('img',''); picture.alt=''; picture.src=photoURL||example; picture.style.objectFit=state.fit;
      const canvas=item('canvas',''); canvas.width=448; canvas.height=312;
      canvas.getContext('2d').drawImage($('waves'),0,0,448,312);
      builtin.prepend(canvas); personal.prepend(picture);
      choices.append(builtin,personal);
      const status=item('p','usage',state.background?'Em uso  /  '+(state.personal?'Minha imagem':'Do sistema'):'Fundo desativado');
      const photo=item('input','');
      photo.type='file'; photo.accept='image/jpeg,image/png,image/webp'; photo.id='photo';
      photo.hidden=true;
      const importButton=button('Importar imagem',()=>photo.click());
      const fit=item('select','');
      fit.setAttribute('aria-label','Ajuste da imagem');
      for(const [value,label] of [['cover','Preencher'],['contain','Ajustar'],['fill','Esticar']]) {
        fit.add(new Option(label,value,false,state.fit===value));
      }
      fit.onchange=()=>{state.fit=fit.value;picture.style.objectFit=fit.value;apply();};
      const action=item('div','actions');
      action.append(importButton,photo,fit);
      async function setImage(blob) {
        if(imageBusy) return;
        imageBusy=true;
        importButton.disabled=true;
        try {
          const durable=await ZyFS.saveImage(blob);
          displayImage(blob); state.personal=true; state.background=true; apply();
          if(page==='wall' && body.isConnected) show('wall');
          notify(durable?(blob?'Imagem salva.':'Exemplo Horizonte restaurado.'):'Imagem temporária. Mantenha uma cópia.');
        } catch(error) { notify('Imagem mantida. '+error.message); }
        finally { imageBusy=false; importButton.disabled=false; photo.value=''; }
      }
      photo.onchange=()=>{if(photo.files[0]) setImage(photo.files[0]);};
      if(photoURL) action.append(button('Restaurar exemplo',()=>{
        if(confirm('Substituir a cópia importada pela ilustração Horizonte?')) setImage(null);
      }));
      panel.append(choices,status,action,item('small','','PNG, JPEG ou WebP até 4 MiB e 16 MP. Só o fundo do sistema acompanha o tema.'));
    }
    function about() {
      const block=item('div','about');
      block.append(item('h2','','ZyOS'),item('span','','Desenvolvido por CEZBYTE'));
      panel.append(block);
      for(const [k,v] of [['Nome','ZyOS Web'],['Versão',version],['Autoria','Zybyte_retr0'],
                           ['Equipe','CEZBYTE'],['Execução','Simulador no navegador']]) {
        const line=item('div','setting',k);
        line.append(item('span','',v)); panel.append(line);
      }
      panel.append(item('small','','Opera na origem atual. O kernel e os drivers do Core ficam na ISO.'));
    }
    function show(key) {
      page=Object.hasOwn(pages,key)?key:'style';
      panel.replaceChildren(item('h2','',pages[page]));
      for(const b of nav.children) b.setAttribute('aria-current',String(b.dataset.page===page));
      if(page==='style') customize();
      if(page==='about') about();
      if(page==='wall') wallpaper();
      if(page==='system') {
        panel.append(toggle('grid','Grade no fundo do sistema'),toggle('clock','Relógio na bandeja'),
          toggle('icons','Ícones da área de trabalho'),toggle('background','Papel de parede'),
          item('p','','Resolução automática · '+innerWidth+' × '+innerHeight+' px'),
          item('small','','Redimensione o navegador para alterar a área disponível.'));
      }
      if(page==='games') {
        panel.append(item('h3','','Circuito'),item('p','','Resolva o desafio de luzes no navegador local, mesmo sem internet.'),
          button('Jogar',()=>open('web',{path:'zyos://jogo'}),'web'));
      }
      panel.scrollTop=0;
    }
    for(const [key,label] of Object.entries(pages)) {
      const entry=button(label,()=>show(key));
      entry.dataset.page=key;
      nav.append(entry);
    }
    show(params.page);
    return {open:p=>show(p.page),refresh:()=>show(page),focus:()=>nav.querySelector('[aria-current=true]').focus(),
      key:e=>{
        if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('input,select')) return;
        if(e.key==='p') show('wall');
        else if(page==='wall' && (e.key==='s'||e.key==='m')) $(e.key==='s'?'builtin':'personal').click();
        else if(page==='style' && ['ArrowLeft','ArrowRight'].includes(e.key)){
          const i=themes.indexOf(preset(state.theme));
          const t=themes[(i+themes.length+(e.key==='ArrowRight'?1:-1))%themes.length];
          panel.querySelector('[data-theme="'+normalize(t.name)+'"]').click();
        } else return;
        e.preventDefault();
      }};
  });
  return {start,register,apps,windows,open,close,notify,power,theme,state,version,themes,icon};
})();
window.Z=Z;
