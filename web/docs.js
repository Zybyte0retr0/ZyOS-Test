// Editores e explorador usam os mesmos registros, inclusive ao mudar de pasta.
(() => {
  'use strict';
  const fs = window.ZyFS;
  const bytes = text => new TextEncoder().encode(text).length;
  const fold = text => text.normalize('NFD').replace(/\p{M}/gu,'').toLocaleLowerCase('pt-BR');
  const byName = (a,b) => a.name.localeCompare(b.name,'pt-BR',{numeric:true});
  const source = name => /\.(zy|js|ts|css|c|cpp|h|py|asm|json|html?)$/i.test(name);
  const page = name => /\.html?$/i.test(name);
  const label = item => item.type==='dir'?'Pasta':page(item.name)?'HTML':source(item.name)?'Código':'Texto';
  function node(tag,cls,text) {
    const el = document.createElement(tag);
    if (cls) el.className=cls;
    if (text!==undefined) el.textContent=text;
    return el;
  }
  function safe(fn) {
    return (...args)=>Promise.resolve().then(()=>fn(...args)).catch(err=>Z.notify(err.message));
  }
  function readName(key,fallback) {
    try {return localStorage.getItem(key) ?? fallback;}
    catch {return fallback;}
  }
  function keep(key,value) {
    try {localStorage.setItem(key,value);}
    catch {Z.notify('Preferência temporária. O navegador bloqueou o armazenamento local.');}
  }
  function unique(files,name,folder) {
    const names = new Set(files.filter(f=>fs.parent(f.path)===folder).map(f=>f.name));
    const dot = name.lastIndexOf('.');
    const base = dot>0?name.slice(0,dot):name;
    const ext = dot>0?name.slice(dot):'';
    let result = name;
    for (let n=2;names.has(result);n++) result=base+' '+n+ext;
    return result;
  }
  function highlight(el, text) {
    // Os trechos vêm de documentos do usuário, nunca de HTML executável.
    const paint = document.createDocumentFragment();
    const re = /(#[^\n]*|\/\/[^\n]*)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|(\b(?:print|let|if|while|end|else|return|function|for|in|const|var|true|false|def|int|void|break|class)\b)|(\b\d+\b)/g;
    let offset=0;
    for (const m of text.matchAll(re)) {
      paint.append(text.slice(offset,m.index),node('span','syntax-'+(m[1]?'comment':m[2]?'string':m[3]?'word':'number'),m[0]));
      offset=m.index+m[0].length;
    }
    paint.append(text.slice(offset)+'\n');
    el.replaceChildren(paint);
  }
  function exportText(name,text) {
    const href = URL.createObjectURL(new Blob([text],{type:'text/plain;charset=utf-8'}));
    const link=node('a');
    link.download=(name||'Nota').replace(/\.txt$/i,'')+'.txt';
    link.href=href;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(href),3000);
  }
  const pending = new Set();
  window.addEventListener('beforeunload',e=>{
    if (pending.size || fs.temporaryChanges) { e.preventDefault(); e.returnValue=true; }
  });

  async function editor(id,body,initial) {
    const code = id==='code';
    const key = 'zyos.web.'+id;
    const suggest = code?'Programa.zy':'Nova nota.txt';
    const get = name=>body.querySelector('#'+id+'-'+name);
    const bind = (name,fn)=>get(name).addEventListener('click',safe(fn));
    // A interpolação é limitada a identificadores internos fixos.
    body.innerHTML = `
    <section class="doc-view">
      <div class="doc-toolbar">
        <button id="${id}-new" class="doc-command">+ ${code?'Novo':'Nova nota'}</button>
        <input id="${id}-title" aria-label="Título" maxlength="100" placeholder="Título" title="Edite o título e salve para renomear">
        <select id="${id}-folder" aria-label="Pasta" title="Pasta de destino"></select>
        <button id="${id}-save" class="doc-command" title="Salvar (Ctrl+S)">Salvar</button>
        <details class="doc-menu">
          <summary aria-label="Menu do documento" title="Mais opções">•••</summary>
          <div>
            <button id="${id}-rename">Renomear</button>
            <button id="${id}-menu-save">Salvar · Ctrl+S</button>
            <button id="${id}-duplicate">Salvar cópia</button>
            <button id="${id}-props">Propriedades</button>
          </div>
        </details>
      </div>
      <div class="doc-main">
        <div class="doc-browser">
          <input type="search" id="${id}-search" aria-label="Pesquisar documentos" placeholder="Pesquisar">
          <nav class="doc-list" aria-label="Documentos"></nav>
        </div>
        <div class="doc-pane">
          <div class="doc-find">
            <input type="search" id="${id}-query" placeholder="Localizar" aria-label="Localizar no texto">
            <button id="${id}-find" title="Próximo resultado">Buscar</button>
            ${code?`<input id="${id}-replacement" placeholder="Substituir por" aria-label="Substituir por">
            <button id="${id}-replace">Substituir</button>`:''}
          </div>
          <div class="doc-sheet ${code?'doc-source':''}">
            ${code?'<pre class="doc-lines" aria-hidden="true"></pre><pre class="doc-paint" aria-hidden="true"></pre>':''}
            <textarea id="${id}-text" spellcheck="${!code}" aria-label="${code?'Código-fonte':'Texto da nota'}" wrap="${code?'off':'soft'}" placeholder="${code?'Digite seu código':'Comece a escrever…'}"></textarea>
          </div>
          <div class="doc-conflict" hidden>
            <button id="${id}-copy">Salvar cópia</button>
            <button id="${id}-reload">Recarregar versão salva</button>
          </div>
        </div>
      </div>
      <div class="doc-options">
        <label><input type="checkbox" id="${id}-auto"> Salvar automaticamente</label>
        <button id="${id}-export">Exportar TXT</button>
        <button id="${id}-delete">Excluir</button>
      </div>
      <footer class="doc-status">
        <span id="${id}-status" role="status"></span>
        <small class="doc-count" title="Tamanho em UTF-8"></small>
      </footer>
    </section>`;
    const {title,text,folder,auto,query,search,status} = Object.fromEntries(
      ['title','text','folder','auto','query','search','status'].map(name=>[name,get(name)]));
    const list=body.querySelector('.doc-list'), conflict=body.querySelector('.doc-conflict');
    const lines=body.querySelector('.doc-lines'), paint=body.querySelector('.doc-paint');
    const menu=body.querySelector('.doc-menu');
    menu.addEventListener('click',e=>{if(e.target.closest('button'))menu.open=false;});
    menu.addEventListener('focusout',e=>{if (!menu.contains(e.relatedTarget)) menu.open=false;});
    let records=[], current=null, dirty=false, serial=0, timer, writing, disposed=false, readSerial=0;
    let conflicted=false;
    await fs.ready;
    auto.checked=readName(key+'.auto','1')==='1';
    function message(msg,bad=false) {
      status.textContent=msg;
      status.classList.toggle('doc-error',bad);
    }
    function showSaved() {
      if (!fs.persistent) message('Temporário · só nesta sessão. Exporte o texto.',true);
      else message(current?'Salvo · revisão '+current.rev:'Rascunho');
    }
    function syncScroll() {
      if (!code) return;
      lines.scrollTop=text.scrollTop;
      paint.scrollTop=text.scrollTop;
      paint.scrollLeft=text.scrollLeft;
    }
    function updateText() {
      const size=bytes(text.value);
      body.querySelector('.doc-count').textContent=size.toLocaleString('pt-BR')+' B / 256 KiB';
      if (code) {
        const count=text.value.split('\n').length;
        lines.textContent=Array.from({length:count},(_,i)=>i+1).join('\n')+'\n';
        if (size<=262144) highlight(paint,text.value);
        else paint.textContent=text.value;
        syncScroll();
      }
    }
    function renderList() {
      const filter=fold(search.value);
      const view=records.filter(r=>r.type==='file' && fold(r.path).includes(filter))
        .sort((a,b)=>Number(source(b.name)===code)-Number(source(a.name)===code) || byName(a,b));
      list.replaceChildren();
      for (const file of view) {
        const item=node('button','doc-item');
        item.title=file.path;
        item.dataset.path=file.path;
        item.setAttribute('aria-pressed',String(file.id===current?.id));
        item.append(node('span','',file.name),node('small','',fs.parent(file.path)));
        item.addEventListener('click',safe(()=>open({path:file.path})));
        list.append(item);
      }
      if (!view.length) list.append(node('small','doc-empty','Nenhum documento'));
    }
    async function refresh() {
      const run=++readSerial;
      const next=await fs.all();
      if (disposed || run!==readSerial) return;
      records=next;
      const dir=folder.value || '/';
      const names=['/',...next.filter(r=>r.type==='dir').map(r=>r.path).sort()];
      if (!names.includes(dir)) names.push(dir);
      folder.replaceChildren(...names.map(path=>new Option(path==='/'?'ZyFS':path,path)));
      folder.value=dir;
      renderList();
      if (!writing && current) {
        const remote=records.find(f=>f.id===current.id);
        if (!remote || remote.rev!==current.rev) {
          if (!dirty && remote) {
            const latest=await fs.get(remote.path);
            if (!disposed && !dirty && !writing && latest && latest.id===current?.id) present(latest);
          } else {
            if (dirty) {conflicted=true;clearTimeout(timer);}
            conflict.hidden=false;
            message(remote?'Alterado em outra janela. Guarde uma cópia.':'Arquivo removido. Salve uma cópia para recuperar.',true);
          }
        }
      }
    }
    function present(file,dir='/',suggested=suggest) {
      dirty=false;
      conflicted=false;
      pending.delete(id);
      serial++;
      clearTimeout(timer);
      current=file;
      title.value=file?file.name:unique(records,suggested,dir);
      const target=file?fs.parent(file.path):dir;
      if (![...folder.options].some(o=>o.value===target)) folder.add(new Option(target,target));
      folder.value=target;
      text.value=file?.body ?? '';
      text.scrollTop=0;
      text.scrollLeft=0;
      get('delete').disabled=!file;
      conflict.hidden=true;
      renderList();
      updateText();
      showSaved();
    }
    async function commit(copy=false) {
      clearTimeout(timer);
      const seq=serial, titleAtSave=title.value.trim(), dir=folder.value, bodyAtSave=text.value;
      let target=titleAtSave;
      message('Salvando…');
      try {
        if (copy) target=unique(await fs.all(),titleAtSave||suggest,dir);
        const file=await fs.save(copy?null:current,fs.child(dir,target),bodyAtSave);
        current=file;
        get('delete').disabled=false;
        conflicted=false;
        conflict.hidden=true;
        if (seq===serial) {
          title.value=file.name;
          dirty=false;
          pending.delete(id);
          showSaved();
        } else message('Alterações pendentes');
        if (fs.persistent) keep(key+'.last',file.id);
        safe(refresh)();
        return true;
      } catch (err) {
        message('Falha · '+err.message,true);
        conflicted=err.code==='conflict'||err.code==='duplicate';
        conflict.hidden=!conflicted;
        return false;
      }
    }
    async function save(copy=false) {
      clearTimeout(timer);
      while (writing) {
        if (!await writing && !copy) return false;
        if (!dirty && !copy) return true;
      }
      if (!dirty && current && !copy) { showSaved(); return true; }
      writing=commit(copy);
      try { return await writing; }
      finally { writing=null; }
    }
    function mark() {
      dirty=true;
      serial++;
      pending.add(id);
      message(fs.persistent?'Alterações pendentes':'Temporário · alterações pendentes');
      clearTimeout(timer);
      if (auto.checked && !conflicted) timer=setTimeout(()=>save(),750);
    }
    async function preserve() {
      while (dirty || writing) if (!await save()) return false;
      return true;
    }
    async function open(params={}) {
      if (!params?.path && !params?.create) return;
      if (!await preserve()) return;
      if (params.create) {
        present(null,params.folder||folder.value||'/');
        title.focus();
        title.select();
        return;
      }
      const file=await fs.get(params.path);
      if (dirty) return;
      if (file?.type!=='file') {Z.notify('Arquivo não encontrado.');return;}
      present(file);
      keep(key+'.last',file.id);
      text.focus();
    }
    async function erase() {
      if (!current || !confirm('Excluir “'+current.name+'” e suas alterações?')) return;
      clearTimeout(timer);
      if (writing && !await writing) return;
      await fs.remove(current);
      present(null);
      await refresh();
      text.focus();
    }
    function find() {
      if (!query.value) {query.focus();return false;}
      const at=text.value.indexOf(query.value,text.selectionEnd);
      const pos=at>=0?at:text.value.indexOf(query.value);
      if (pos===-1) {Z.notify('Texto não encontrado.'); return false;}
      text.focus();
      text.setSelectionRange(pos,pos+query.value.length);
      if (code) {
        text.scrollTop=(text.value.slice(0,pos).split('\n').length-1)*parseFloat(getComputedStyle(text).lineHeight);
        syncScroll();
      }
      return true;
    }
    function properties() {
      if (!current) {Z.notify('Salve o documento para consultar as propriedades.');return;}
      details(current);
    }
    auto.addEventListener('change',()=>{
      keep(key+'.auto',auto.checked?'1':'0');
      clearTimeout(timer);
      if (auto.checked && dirty) mark();
    });
    title.addEventListener('input',mark);
    title.addEventListener('keydown',e=>{if (e.key==='Enter') {save();text.focus();}});
    folder.addEventListener('change',mark);
    search.addEventListener('input',renderList);
    text.addEventListener('input',()=>{mark();updateText();});
    text.addEventListener('scroll',syncScroll);
    query.addEventListener('keydown',e=>{if(e.key==='Enter') find();});
    bind('new',()=>open({create:true}));
    bind('rename',()=>{title.focus();title.select();});
    bind('props',properties);
    bind('save',()=>save());
    bind('menu-save',()=>save());
    bind('duplicate',()=>save(true));
    bind('copy',()=>save(true));
    bind('reload',async()=>{
      if (dirty && !confirm('Descartar alterações locais e recarregar?')) return;
      const match=current && (await fs.all()).find(f=>f.id===current.id);
      present(match?await fs.get(match.path):null);
    });
    bind('delete',erase);
    bind('export',()=>exportText(title.value,text.value));
    bind('find',find);
    if (code) bind('replace',()=>{
      if (!query.value) {query.focus();return;}
      if (text.value.slice(text.selectionStart,text.selectionEnd)!==query.value && !find()) return;
      text.setRangeText(get('replacement').value,text.selectionStart,text.selectionEnd,'end');
      text.focus();
      mark();
      updateText();
    });
    await refresh();
    const remembered=readName(key+'.last','');
    const last=records.find(item=>item.id===remembered);
    const first=initial?.path||last?.path||(code?'/demo.zy':'/notas.txt');
    present(await fs.get(first));
    if (initial?.create) await open(initial);
    const unwatch=fs.watch(safe(refresh));
    return {
      open:safe(open), focus:()=>text.focus(), active:on=>{if(on)safe(refresh)();},
      beforeClose:preserve,
      close:()=>{disposed=true; clearTimeout(timer); unwatch(); pending.delete(id);},
      key:e=>{
        if (!e.ctrlKey || e.altKey) return;
        const action={s:()=>save(),n:()=>open({create:true}),f:()=>{query.focus();query.select();}}[e.key.toLowerCase()];
        if (action) {e.preventDefault();safe(action)();}
      }
    };
  }

  function details(item) {
    const formatted=time=>new Date(time).toLocaleString('pt-BR');
    alert([item.path, label(item)+' · '+item.bytes+' B', 'Criado em '+formatted(item.created),
      'Atualizado em '+formatted(item.updated),'Revisão '+item.rev,
      fs.persistent?'IndexedDB deste navegador':'Memória temporária'].join('\n'));
  }
  let clipboard;
  async function explorer(body,initial) {
    const get = name=>body.querySelector('#files-'+name);
    const bind = (name,fn)=>get(name).addEventListener('click',safe(fn));
    body.innerHTML=`
      <section class="doc-view">
        <div class="doc-toolbar">
          <div class="file-trail">
            <button id="files-up" title="Pasta anterior" aria-label="Pasta anterior">↑</button>
            <span>ZyFS</span><b>›</b><span id="files-path"></span>
          </div>
          <button class="doc-command" id="files-mkdir">+ Pasta</button>
          <button class="doc-command" id="files-program">+ Código</button>
          <button class="doc-command" id="files-new">+ Nota</button>
        </div>
        <div class="doc-main">
          <div class="doc-browser">
            <input type="search" id="files-search" aria-label="Pesquisar arquivos" placeholder="Pesquisar">
            <nav class="doc-list" aria-label="Atalhos de Arquivos">
              <button data-mode="all">Todos</button>
              <button data-mode="code">Projetos</button>
              <button data-mode="text">Documentos</button>
              <button data-mode="recent">Recentes</button>
            </nav>
          </div>
          <div class="doc-pane">
            <div class="file-head"><span>Nome</span><span>Tipo</span><span>Tamanho</span></div>
            <div id="files-list"></div>
          </div>
        </div>
        <div class="doc-options">
          <button id="files-open">Abrir</button>
          <button id="files-code">Editar em Código</button>
          <button id="files-copy">Copiar</button>
          <button id="files-paste">Colar</button>
          <button id="files-rename">Renomear</button>
          <button id="files-delete">Excluir</button>
          <button id="files-props">Propriedades</button>
        </div>
        <footer class="doc-status" id="files-status" role="status"></footer>
      </section>`;
    const list=get('list'), search=get('search'), status=get('status');
    let dir='/',mode='all',selected=null,records=[],rows=[],refreshId=0;
    function choose(item,focus=false) {
      selected=item;
      for (const row of list.querySelectorAll('.file-row')) {
        row.setAttribute('aria-pressed',String(row.dataset.path===item?.path));
        if (focus && row.dataset.path===item?.path) row.focus();
      }
      for (const name of ['open','props','delete','rename','copy']) get(name).disabled=!item;
      get('code').disabled=!item || item.type==='dir';
      get('paste').disabled=!clipboard;
      get('up').disabled=dir==='/' && mode==='all';
      status.textContent=[fs.persistent?'ZyFS':'Temporário', rows.length+' de 1.024 itens', item?.path].filter(Boolean).join(' · ');
    }
    function draw() {
      const filter=fold(search.value);
      rows=records.filter(f=>{
        if (filter && !fold(f.path).includes(filter)) return false;
        if (mode==='all') return filter ? f.path.startsWith(dir==='/'?'/':dir+'/') : fs.parent(f.path)===dir;
        if (f.type!=='file') return false;
        return mode==='recent' || source(f.name)===(mode==='code');
      });
      rows.sort(mode==='recent' ? (a,b)=>b.updated-a.updated : (a,b)=>a.type.localeCompare(b.type)||byName(a,b));
      list.replaceChildren();
      for (const item of rows) {
        const button=node('button','file-row');
        button.dataset.path=item.path;
        button.title=item.path;
        const name=node('span','',mode==='all'&&!filter?item.name:item.path.slice(1));
        name.className=item.type==='dir'?'file-folder':source(item.name)?'file-program':'file-document';
        button.append(name,node('span','',label(item)),node('span','',item.type==='dir'?'—':item.bytes+' B'));
        button.addEventListener('click',()=>choose(item));
        button.addEventListener('dblclick',safe(()=>launch(item)));
        button.addEventListener('keydown',e=>{
          if (e.key==='Enter') {e.preventDefault();safe(launch)(item);}
        });
        list.append(button);
      }
      if (!rows.length) list.append(node('p','doc-empty',filter?'Nenhum resultado':'Pasta vazia'));
      choose(rows.find(f=>f.id===selected?.id)||rows[0]||null);
      for (const button of body.querySelectorAll('[data-mode]')) {
        const on=button.dataset.mode===mode;
        if (on) get('path').textContent=dir==='/'?button.textContent:dir;
        button.setAttribute('aria-pressed',String(on));
      }
    }
    async function refresh() {
      const stamp=++refreshId;
      const next=await fs.all();
      if (stamp!==refreshId) return;
      records=next;
      if (dir!=='/' && !records.some(f=>f.path===dir && f.type==='dir')) dir='/';
      draw();
    }
    function navigate(path,nextMode='all') {
      dir=path;
      search.value='';
      mode=nextMode;
      draw();
    }
    function launch(item) {
      if (!item) return;
      if (item.type==='dir') {navigate(item.path);return;}
      return Z.open(page(item.name)?'web':source(item.name)?'code':'notes',{path:item.path});
    }
    async function open(params) {
      if (!params?.path) return;
      const item=await fs.get(params.path);
      if (!item) {Z.notify('Caminho não encontrado.');return;}
      await refresh();
      selected=item;
      navigate(item.type==='dir'?item.path:fs.parent(item.path));
    }
    async function reveal(item) {
      // O filtro anterior pode deixar de incluir o item após renomear ou criar.
      await refresh();
      selected=item;
      navigate(fs.parent(item.path));
    }
    async function addFolder() {
      const name=prompt('Nome da pasta (até 100 caracteres)');
      if (name===null) return;
      await reveal(await fs.mkdir(fs.child(dir,name)));
    }
    async function rename() {
      if (!selected) return;
      const name=prompt('Novo nome (até 100 caracteres)',selected.name);
      if (name===null || name===selected.name) return;
      await reveal(await fs.move(selected,fs.child(fs.parent(selected.path),name)));
    }
    async function erase() {
      if (selected && confirm('Excluir “'+selected.name+'”?')) {
        await fs.remove(selected);
        await refresh();
      }
    }
    function copy() {
      if (!selected) return;
      clipboard=selected;
      get('paste').disabled=false;
      status.textContent='Copiado · '+clipboard.path;
    }
    async function paste() {
      if (!clipboard) return;
      const name=unique(records,clipboard.name,dir);
      await reveal(await fs.move(clipboard,fs.child(dir,name),true));
    }
    function newFile(app) {return Z.open(app,{create:true,folder:dir});}
    const edit=()=>selected && selected.type==='file' && Z.open('code',{path:selected.path});
    for (const button of body.querySelectorAll('[data-mode]')) {
      button.addEventListener('click',()=>navigate('/',button.dataset.mode));
    }
    search.addEventListener('input',draw);
    search.addEventListener('keydown',e=>{if(e.key==='Enter')safe(launch)(selected);});
    bind('up',()=>navigate(fs.parent(dir)));
    bind('mkdir',addFolder);
    bind('program',()=>newFile('code'));
    bind('new',()=>newFile('notes'));
    bind('open',()=>launch(selected));
    bind('code',edit);
    bind('rename',rename);
    bind('copy',copy);
    bind('paste',paste);
    bind('delete',erase);
    bind('props',()=>details(selected));
    await refresh();
    await open(initial);
    const unwatch=fs.watch(safe(refresh));
    return {
      open:safe(open), active:on=>{if(on)safe(refresh)();}, close:unwatch,
      focus:()=>list.querySelector('[aria-pressed=true]')?.focus(),
      key:e=>{
        const key=e.key.toLowerCase();
        const action=e.ctrlKey ?
          {n:()=>newFile('notes'),f:()=>search.focus(),c:copy,v:paste}[key] :
          {delete:erase,f2:rename,e:edit,n:()=>newFile('notes'),p:()=>newFile('code'),
           arrowup:()=>choose(rows[Math.max(0,rows.indexOf(selected)-1)],true),
           arrowdown:()=>choose(rows[Math.min(rows.length-1,rows.indexOf(selected)+1)],true)}[key];
        if (e.target===search && !(e.ctrlKey && ['n','f'].includes(key))) return;
        if (action) {e.preventDefault();safe(action)();}
      }
    };
  }
  Z.register('files',explorer);
  for (const id of ['notes','code']) Z.register(id,(body,params)=>editor(id,body,params));
})();
