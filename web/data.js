// Volume do simulador. Nunca acessa arquivos do hospedeiro por caminho.
(() => {
  'use strict';
  const limit = { entries:1024, name:100, path:512, text:262144, image:4194304, pixels:16000000 };
  const stamp = () => Date.now();
  const uuid = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, '0')).join('');
  const root = Object.freeze({ id:'/', name:'/', path:'/', type:'dir', created:0, updated:0, rev:1, bytes:0 });
  const encoder = new TextEncoder();
  const subscribers = new Set();
  const seed = [
    ['/notas.txt', ''],
    ['/demo.zy', '# Zy / meu primeiro programa\nprint "Quadrados"\ni = 1\nwhile i < 6\n    print i * i\n    i = i + 1\nend\n'],
    ['/guia.txt', 'Bem-vindo ao ZyOS Web.\n\nUse Arquivos para organizar seus documentos. Salve em Notas ou Código com Ctrl+S. Use Exportar para fazer uma cópia externa em TXT.\n\nNo Terminal, digite help para consultar os comandos.'],
    ['/index.html', '<!doctype html>\n<html lang="pt-BR">\n<title>ZyOS</title>\n<h1>Minha página</h1>\n<p>Olá, mundo!</p>\n</html>\n']
  ];
  function requireThat(ok, message, code='invalid') {
    if (!ok) throw Object.assign(new Error(message), {code});
  }
  function resolve(cwd, path) {
    requireThat(typeof cwd === 'string' && typeof path === 'string', 'Caminho inválido.');
    const parts = [];
    for (const raw of (path.startsWith('/') ? path : cwd+'/'+path).split('/')) {
      if (!raw || raw === '.') continue;
      if (raw === '..') { parts.pop(); continue; }
      const name = raw.normalize('NFC');
      requireThat(name.trim() === name && name.length <= limit.name && !/[\u0000-\u001f\u007f\\]/.test(name),
        'Nome inválido. Use até 100 caracteres, sem barras ou espaços nas extremidades.');
      parts.push(name);
    }
    const result = '/'+parts.join('/');
    requireThat(result.length <= limit.path, 'O caminho excede 512 caracteres.');
    return result;
  }
  const parent = path => path.slice(0,path.lastIndexOf('/')) || '/';
  const basename = path => path.slice(path.lastIndexOf('/')+1);
  const full = path => resolve('/', path);
  function child(folder, name) {
    requireThat(typeof name === 'string' && name.trim() && !['.', '..'].includes(name) && !name.includes('/'), 'Informe um nome sem barras.');
    return resolve(folder, name);
  }
  function entry(path, type, body='') {
    const now = stamp();
    return {id:uuid(), path, name:basename(path), type, created:now, updated:now, rev:1,
            bytes:encoder.encode(body).length};
  }
  function validate(body) {
    requireThat(typeof body === 'string' && !body.includes('\0'), 'Conteúdo de texto inválido.');
    const bytes = encoder.encode(body).length;
    requireThat(bytes <= limit.text, 'O texto excede 256 KiB. Exporte uma cópia.');
    return bytes;
  }

  // Metadados e conteúdo têm chaves distintas. Listar a pasta não lê todos os textos.
  const docs = ['entries','contents'];
  let db, memory, channel, temporaryChanges = false, problem = '', queue = Promise.resolve();
  function seedVolume(add) {
    for (const [path, text] of seed) {
      const file = entry(path,'file',text);
      add('entries', path, file);
      add('contents', file.id, text);
    }
  }
  function temporary(reason) {
    problem = reason;
    memory = {entries:new Map(), contents:new Map(), images:new Map()};
    seedVolume((name,key,val)=>memory[name].set(key,val));
  }
  function init() {
    return new Promise(done => {
      let settled = false;
      const fail = msg => {
        if (settled) return;
        settled = true;
        clearTimeout(timer);
        temporary(msg);
        done();
      };
      const timer = setTimeout(()=>fail('Tempo esgotado ao abrir o armazenamento.'), 3500);
      try {
        const request = indexedDB.open('ZyOS-Web',1);
        request.onupgradeneeded = () => {
          const store = request.result;
          for (const name of [...docs, 'images']) store.createObjectStore(name);
          seedVolume((name,key,val)=>request.transaction.objectStore(name).put(val,key));
        };
        request.onblocked = () => fail('Banco bloqueado por outra janela.');
        request.onerror = () => fail('Não foi possível abrir o IndexedDB.');
        request.onsuccess = () => {
          if (settled) { request.result.close(); return; }
          settled = true;
          clearTimeout(timer);
          db = request.result;
          db.onversionchange = () => {
            db.close();
            problem = 'Banco atualizado em outra aba. Exporte alterações e recarregue.';
          };
          db.onclose = () => { problem = 'Conexão encerrada. Exporte alterações e recarregue.'; };
          try {
            channel = new BroadcastChannel('ZyOS-Web-docs');
            channel.onmessage = () => notify(false);
          } catch { /* O controle de revisão independe do canal. */ }
          done();
        };
      } catch { fail('O navegador bloqueou o IndexedDB.'); }
    });
  }
  function notify(local) {
    if (local && channel) channel.postMessage('change');
    for (const fn of subscribers) fn();
  }
  // Em RAM, uma escrita só troca o mapa se toda a operação terminar.
  function inMemory(stores, write, task) {
    const run = async () => {
      const draft = {...memory};
      if (write) for (const name of stores) draft[name] = new Map(memory[name]);
      const value = await task({
        get:(name,key)=>draft[name].get(key),
        all:name=>[...draft[name].values()],
        count:name=>draft[name].size,
        put:(name,key,val)=>draft[name].set(key,val),
        del:(name,key)=>draft[name].delete(key)
      });
      if (write) {memory = draft; temporaryChanges = true;}
      return value;
    };
    const result = queue.then(run);
    queue = result.catch(()=>{});
    return result;
  }
  function onDisk(stores, write, task) {
    return new Promise((done,fail) => {
      const tx = db.transaction(stores,write?'readwrite':'readonly');
      let value, reason;
      tx.oncomplete = () => done(value);
      tx.onabort = () => fail(reason || tx.error || new Error('Transação cancelada.'));
      const call = (name,method,...args) => new Promise((resolve,reject) => {
        const request = tx.objectStore(name)[method](...args);
        request.onsuccess = () => resolve(request.result);
        request.onerror = () => reject(request.error);
      });
      const abort = error => {
        reason = error;
        try { tx.abort(); } catch { fail(error); }
      };
      try {
        Promise.resolve(task({
          get:(name,key)=>call(name,'get',key),
          all:name=>call(name,'getAll'),
          count:name=>call(name,'count'),
          put:(name,key,val)=>call(name,'put',val,key),
          del:(name,key)=>call(name,'delete',key)
        })).then(v=>{value=v;},abort);
      } catch (error) { abort(error); }
    });
  }
  const ready = init();
  async function transact(write, task, stores=docs) {
    await ready;
    try {
      const value = await (memory ? inMemory : onDisk)(stores,write,task);
      if (write && stores===docs) notify(true);
      return value;
    } catch (error) {
      if (error.name === 'QuotaExceededError') throw new Error('Espaço insuficiente. Exporte seu texto.');
      if (error instanceof DOMException) throw new Error(problem || 'Falha no IndexedDB. Tente de novo ou exporte.');
      throw error;
    }
  }
  const meta = (tx,path) => path==='/' ? root : tx.get('entries',path);
  function checkRevision(item, rev, id) {
    requireThat(item && (rev === undefined || item.rev === rev) && (!id || id === item.id),
      'Outra edição mudou ou removeu o arquivo. Guarde uma cópia ou recarregue.', 'conflict');
  }
  async function checkDestination(tx,path) {
    requireThat(!(await meta(tx,path)), 'Este nome já existe. Escolha outro.', 'duplicate');
    requireThat((await meta(tx,parent(path)))?.type === 'dir', 'Pasta de destino indisponível.');
  }
  async function read(tx,path) {
    const file = await meta(tx,path);
    if (!file) return null;
    return {...file, body:file.type==='dir'?'':await tx.get('contents',file.id)};
  }
  function get(path) { return transact(false,tx=>read(tx,full(path))); }
  function all() {
    return transact(false,async tx=>(await tx.all('entries')).map(item=>({...item})));
  }
  function list(dir='/') {
    const path = full(dir);
    return transact(false,async tx=>{
      requireThat((await meta(tx,path))?.type==='dir', 'Pasta não encontrada.');
      return (await tx.all('entries')).filter(item=>parent(item.path)===path).map(item=>({...item}));
    });
  }
  async function stats() {
    const items = await all();
    const files = items.filter(item=>item.type==='file');
    return {files:files.length, dirs:items.length-files.length, bytes:files.reduce((n,f)=>n+f.bytes,0)};
  }
  async function create(tx,path,type,body='') {
    validate(body);
    await checkDestination(tx,path);
    requireThat(await tx.count('entries') < limit.entries, 'Volume cheio. Limite de 1.024 itens.');
    const item = entry(path,type,body);
    await tx.put('entries',path,item);
    if (type==='file') await tx.put('contents',item.id,body);
    return {...item, body};
  }
  async function update(tx, old, path, body) {
    requireThat(old.type==='file', 'O destino é uma pasta.');
    const bytes = validate(body);
    if (old.path!==path) {
      await checkDestination(tx,path);
      await tx.del('entries',old.path);
    }
    const item = {...old,path,name:basename(path),bytes,updated:stamp(),rev:old.rev+1};
    await tx.put('entries',path,item);
    await tx.put('contents',item.id,body);
    return {...item, body};
  }
  function save(previous, target, body) {
    const path = full(target);
    return transact(true,async tx=>{
      if (!previous) return create(tx,path,'file',body);
      const old = await meta(tx,previous.path);
      checkRevision(old,previous.rev,previous.id);
      return update(tx,old,path,body);
    });
  }
  function write(target,body,rev) {
    const path = full(target);
    return transact(true,async tx=>{
      const old = await meta(tx,path);
      if (rev!==undefined) checkRevision(old,rev);
      return old ? update(tx,old,path,body) : create(tx,path,'file',body);
    });
  }
  function mkdir(path) { return transact(true,tx=>create(tx,full(path),'dir')); }
  function touch(target) {
    const path = full(target);
    return transact(true,async tx=>{
      const item = await read(tx,path);
      if (!item) return create(tx,path,'file');
      return item;
    });
  }
  function move(previous,target,copy=false) {
    const path = full(target), source = previous.path;
    return transact(true,async tx=>{
      const item = await meta(tx,source);
      checkRevision(item,previous.rev,previous.id);
      requireThat(source!=='/' && !path.startsWith(source+'/'), 'Destino inválido.');
      await checkDestination(tx,path);
      const entries = [item];
      if (item.type==='dir') {
        entries.push(...(await tx.all('entries')).filter(f=>f.path.startsWith(source+'/')));
      }
      if (copy) requireThat((await tx.count('entries'))+entries.length<=limit.entries,'Volume cheio.');
      for (const old of entries) {
        const dest = full(path+old.path.slice(source.length));
        const next = {...old,path:dest,name:basename(dest),updated:stamp(),rev:old.rev+1};
        if (!copy) await tx.del('entries',old.path);
        else {
          next.id=uuid();
          next.rev=1;
          next.created=next.updated;
          if (old.type==='file') await tx.put('contents',next.id,await tx.get('contents',old.id));
        }
        await tx.put('entries',dest,next);
      }
      return read(tx,path);
    });
  }
  function remove(previous) {
    return transact(true,async tx=>{
      const item = await meta(tx,previous.path);
      checkRevision(item,previous.rev,previous.id);
      requireThat(item.path!=='/', 'A raiz do volume é permanente.');
      if (item.type==='dir') {
        requireThat(!(await tx.all('entries')).some(f=>parent(f.path)===item.path),'Esvazie a pasta antes de excluir.');
      } else await tx.del('contents',item.id);
      await tx.del('entries',item.path);
    });
  }

  async function saveImage(blob) {
    if (blob!==null) {
      requireThat(blob instanceof Blob && blob.size && blob.size<=limit.image, 'Escolha uma imagem não vazia de até 4 MiB.');
      const header = new Uint8Array(await blob.slice(0,12).arrayBuffer());
      const matches = (bytes,offset=0)=>bytes.every((b,i)=>header[i+offset]===b);
      const verified = (blob.type==='image/png' && matches([137,80,78,71,13,10,26,10])) ||
        (blob.type==='image/jpeg' && matches([255,216,255])) ||
        (blob.type==='image/webp' && matches([82,73,70,70]) && matches([87,69,66,80],8));
      requireThat(verified,'Formato inválido. Use PNG, JPEG ou WebP.');
      const image = new Image();
      const url = URL.createObjectURL(blob);
      try {
        image.src=url;
        await image.decode();
      } catch { throw new Error('Dados de imagem incompletos ou inválidos.'); }
      finally { URL.revokeObjectURL(url); }
      requireThat(image.naturalWidth*image.naturalHeight<=limit.pixels,'Use uma imagem de até 16 megapixels.');
    }
    await transact(true, tx=>blob===null ? tx.del('images','wallpaper') : tx.put('images','wallpaper',blob), ['images']);
    return !memory;
  }
  function loadImage() {
    return transact(false,async tx=>(await tx.get('images','wallpaper')) || null,['images']);
  }
  window.ZyFS = Object.freeze({
    ready, get temporaryChanges(){ return temporaryChanges; }, get persistent(){ return !!db && !problem; }, get problem(){ return problem; },
    resolve,parent,basename,child,get,all,list,stats,mkdir,touch,save,write,move,remove,loadImage,saveImage,
    watch(fn) { subscribers.add(fn); return ()=>subscribers.delete(fn); }
  });
})();
