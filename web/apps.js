// Aplicativos do simulador. Todo caminho de documento é relativo ao volume ZyFS Web.
(() => {
  'use strict';
  const { Z, ZyFS: fs } = window;
  const missing = 'Indisponível';
  const fmt = new Intl.NumberFormat('pt-BR');
  const node = (tag, cls = '', text) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  };
  const btn = (label, action, alt) => {
    const el = node('button', 'ax-btn', label);
    el.type = 'button';
    if (alt) {
      el.title = alt;
      el.setAttribute('aria-label', alt);
    }
    el.addEventListener('click', action);
    return el;
  };
  const row = (...children) => {
    const el = node('div', 'ax-row');
    el.append(...children);
    return el;
  };
  const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const bytes = n => Number.isFinite(n) ? fmt.format(n) + ' B' : missing;
  const clock = () => new Date().toLocaleString('pt-BR');
  const elapsed = () => {
    const seconds = Math.floor(performance.now() / 1000);
    return [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
      .map(n => String(n).padStart(2, '0')).join(':');
  };
  const mode = () => fs.persistent ? 'IndexedDB' : 'Sessão temporária';
  function recorded(read) {
    try { return read(); } catch { return undefined; }
  }
  function cpu() {
    const n = recorded(() => navigator.hardwareConcurrency);
    return Number.isInteger(n) && n > 0 ? fmt.format(n) + ' processadores lógicos' : missing;
  }
  function memory() {
    const n = recorded(() => navigator.deviceMemory);
    return Number.isFinite(n) && n > 0 ? n.toLocaleString('pt-BR') + ' GiB' : missing;
  }
  const diagnosticLog = [];
  function log(text) {
    diagnosticLog.push(clock() + '  ' + text);
    if (diagnosticLog.length > 40) diagnosticLog.shift();
  }

  // Terminal com três históricos independentes. A entrada nunca é entregue ao hospedeiro.
  const help = [
    'ls [-l] [pasta]   listar       cd [pasta]    mudar de pasta',
    'pwd               caminho      mkdir nome    criar pasta',
    'touch nome        criar texto  cat arquivo   ler texto',
    'echo texto        repetir      date          data e hora',
    'theme [nome]      paleta       sysinfo       ambiente',
    'version           versão       clear         limpar',
    'open aplicativo   abrir        help          comandos',
    'notes [arquivo]   Notas        code [nome]   Código',
    'web [endereço]    Navegador    files         pasta atual',
    'reboot            reiniciar o simulador      shutdown    encerrar',
    '↑ ↓ histórico · Tab completa comandos · caminhos aceitam espaços.'
  ].join('\n');
  const commands = 'help clear ls cd pwd mkdir touch cat echo date version sysinfo theme reboot shutdown open notes code files web'.split(' ');
  function argument(raw) {
    const s = raw.trim();
    if (s.length >= 2 && (s[0] === '"' || s[0] === "'") && s.endsWith(s[0])) return s.slice(1, -1);
    return s;
  }
  async function run(tab, raw, print) {
    const line = raw.trim();
    const token = line.split(/\s+/, 1)[0];
    const cmd = token.toLowerCase();
    const arg = argument(line.slice(token.length));
    const path = name => fs.resolve(tab.cwd, name);
    const needName = () => {
      if (!arg) throw Error('Informe um caminho depois de ' + cmd + '.');
      return path(arg);
    };
    await fs.ready;
    switch (cmd) {
      case 'help': case 'ajuda': return print(help);
      case 'clear': case 'limpar': tab.text = ''; return;
      case 'pwd': return print(tab.cwd);
      case 'echo': return print(arg);
      case 'date': return print(clock());
      case 'version': return print('ZyOS Web ' + Z.version + ' · CEZBYTE');
      case 'sysinfo': {
        const info = await fs.stats();
        return print(['ZyOS Web ' + Z.version + ' · simulador · ' + elapsed(),
          'Concorrência informada pelo navegador · ' + cpu(),
          'Memória estimada pelo navegador · ' + memory(),
          mode() + ' · ' + info.files + ' arquivos · ' + bytes(info.bytes) + ' de texto UTF-8'].join('\n'));
      }
      case 'ls': {
        const detail = /^-l(?:\s|$)/.test(arg);
        const dir = detail ? argument(arg.slice(2)) : arg;
        const entries = await fs.list(dir ? path(dir) : tab.cwd);
        const lines = entries.map(item => {
          const label = item.name + (item.type === 'dir' ? '/' : '');
          return detail ? (item.type === 'dir' ? 'pasta' : bytes(item.bytes)).padStart(14) + '  ' + label : label;
        });
        return print(lines.join('\n') || '(pasta vazia)');
      }
      case 'cd': {
        const next = arg ? path(arg) : '/';
        if (next !== '/' && (await fs.get(next))?.type !== 'dir') throw Error('Pasta não encontrada.');
        tab.cwd = next;
        return;
      }
      case 'mkdir': case 'touch': {
        const result = await fs[cmd](needName());
        return print(result.path + ' · ' + mode());
      }
      case 'cat': {
        const file = await fs.get(needName());
        if (file?.type !== 'file') throw Error('Arquivo de texto não encontrado.');
        return print(file.body);
      }
      case 'theme':
        if (arg && !Z.theme(arg.toLowerCase())) throw Error('Tema desconhecido. Digite theme para listar.');
        return print('Tema ' + Z.state.theme + ' · ' + Z.themes.map(t => t.name).join(' / '));
      case 'reboot': case 'shutdown': Z.power(cmd); return;
      case 'web': Z.open('web', arg ? {path: /^(?:https?|zyos):\/\//i.test(arg) ? arg : path(arg)} : {}); return;
      case 'files': Z.open('files', {path: tab.cwd}); return;
      case 'notes': case 'code': {
        if (arg && (await fs.get(path(arg)))?.type !== 'file') throw Error('Arquivo ausente. Use touch para criar.');
        Z.open(cmd, arg ? {path: path(arg)} : {});
        return;
      }
      case 'open': {
        const name = normalize(arg);
        const id = Object.keys(Z.apps).find(k => k === name || normalize(Z.apps[k]) === name);
        if (!id) throw Error('Aplicativo desconhecido. Disponíveis · ' + Object.values(Z.apps).join(', '));
        Z.open(id);
        return;
      }
      default: throw Error('Comando desconhecido. Digite help para listar.');
    }
  }

  Z.register('term', body => {
    body.classList.add('ax-app', 'ax-terminal');
    const bar = row();
    const out = node('pre');
    out.id = 'termout';
    out.setAttribute('role', 'log');
    const prompt = node('span');
    const input = node('input');
    input.id = 'termin';
    input.autocomplete = 'off';
    input.spellcheck = false;
    input.maxLength = 2048;
    input.setAttribute('aria-label', 'Comando');
    const screen = node('div', 'ax-screen');
    screen.tabIndex = 0;
    screen.append(out, row(prompt, input));
    screen.addEventListener('click', () => {
      if (!window.getSelection()?.toString()) input.focus();
    });
    let current = 0;
    const tabs = [0, 1, 2].map(i => {
      const button = btn('Aba ' + (i + 1), () => select(i));
      bar.append(button);
      return {button, cwd: '/', text: 'ZyOS Web ' + Z.version + ' · Terminal\nDigite help para listar comandos.\n', history: [], index: 0, draft: '', busy: false};
    });
    bar.append(node('small', 'ax-end', '↑ ↓ Histórico'));
    function render() {
      const tab = tabs[current];
      tabs.forEach(t => t.button.setAttribute('aria-pressed', String(t === tab)));
      out.textContent = tab.text;
      prompt.textContent = tab.cwd + ' ›';
      prompt.title = tab.cwd;
      input.readOnly = tab.busy;
      screen.scrollTop = screen.scrollHeight;
    }
    function select(i) {
      tabs[current].draft = input.value;
      current = i;
      render();
      input.value = tabs[i].draft;
      input.focus();
    }
    input.addEventListener('keydown', async ev => {
      const tab = tabs[current];
      if (tab.busy || ev.isComposing) return;
      if (ev.key === 'ArrowUp' || ev.key === 'ArrowDown') {
        ev.preventDefault();
        if (tab.index === tab.history.length) tab.draft = input.value;
        tab.index = Math.max(0, Math.min(tab.history.length, tab.index + (ev.key === 'ArrowUp' ? -1 : 1)));
        input.value = tab.history[tab.index] ?? tab.draft;
      } else if (ev.key === 'Tab' && !ev.shiftKey && input.value) {
        const matches = commands.filter(cmd => cmd.startsWith(input.value.toLowerCase()));
        if (matches.length === 1) {
          ev.preventDefault();
          input.value = matches[0] + ' ';
        }
      } else if (ev.key === 'Enter' && input.value.trim()) {
        ev.preventDefault();
        const raw = input.value;
        input.value = tab.draft = '';
        tab.history.push(raw);
        if (tab.history.length > 60) tab.history.shift();
        tab.index = tab.history.length;
        tab.busy = true;
        const print = value => { tab.text += value + '\n'; };
        print(tab.cwd + ' › ' + raw);
        render();
        try { await run(tab, raw, print); }
        catch (err) { print(err.message); }
        finally {
          tab.busy = false;
          if (tab.text.length > 524288) tab.text = '…\n' + tab.text.slice(-524288);
          if (tab === tabs[current]) render();
        }
      }
    });
    body.append(bar, screen);
    render();
    return {focus: () => input.focus()};
  });

  // Circuito usa as mesmas nove sequências reversíveis do Core.
  function circuit(frame) {
    const levels = [16, 257, 42, 341, 201, 181, 329, 127, 354];
    const info = node('div');
    const status = node('p');
    status.setAttribute('role', 'status');
    const next = btn('', () => reset(!board));
    info.append(node('h2', '', 'Circuito'), status, node('p', '', 'Apague todas as luzes. Cada toque inverte a peça e as vizinhas em cruz.'), next);
    const grid = node('div', 'ax-grid');
    let board, moves, level = 0;
    const cells = Array.from({length: 9}, (_, i) => btn(String(i + 1), () => tap(i)));
    grid.append(...cells);
    const game = row(info, grid);
    game.classList.add('ax-circuit');
    frame.append(game);
    function flip(i) {
      const b = 1 << i;
      board ^= (b | b << 3 | b >> 3 | (i % 3 ? b >> 1 : 0) | (i % 3 < 2 ? b << 1 : 0)) & 511;
    }
    function reset(advance) {
      if (advance) level = (level + 1) % levels.length;
      board = moves = 0;
      cells.forEach((_, i) => { if ((1 << i) & levels[level]) flip(i); });
      render();
    }
    function tap(i) {
      if (!board) return;
      flip(i);
      moves++;
      render();
      if (!board) next.focus();
    }
    function render() {
      status.textContent = 'Fase ' + (level + 1) + '  ·  Jogadas ' + moves + (board ? '' : '  ·  Circuito resolvido!');
      next.textContent = board ? 'Reiniciar' : level === levels.length - 1 ? 'Jogar de novo' : 'Próxima fase';
      cells.forEach((cell, i) => {
        const on = Boolean(board & (1 << i));
        cell.setAttribute('aria-pressed', String(on));
        cell.disabled = !board;
      });
    }
    reset(false);
    return key => {
      if (/^[1-9]$/.test(key)) tap(Number(key) - 1);
      if (key.toLowerCase() === 'r') reset(false);
    };
  }

  // Exibe somente texto, títulos e parágrafos, sem criar DOM a partir de marcação externa.
  function readFile(frame, file) {
    if (!/\.html?$/i.test(file.name)) {
      frame.append(node('pre', '', file.body));
      return;
    }
    // Delimitadores incompletos também precisam de custo linear. O arquivo
    // continua disponível por inteiro no editor, mesmo em prévias limitadas.
    const limit = 2048;
    const parts = file.body.split(/(<[^<>]*>)/, limit);
    const entities = {lt: '<', gt: '>', amp: '&', quot: '"', apos: "'"};
    let tag = 'p', hidden = '';
    for (const part of parts) {
      if (part.startsWith('<') && part.endsWith('>')) {
        const boundary = /^<(\/?)(\w+)\b/.exec(part);
        if (!boundary) continue;
        const name = boundary[2].toLowerCase();
        if (hidden) {
          if (boundary[1] && name === hidden) hidden = '';
        } else if (!boundary[1] && ['head', 'title', 'script', 'style'].includes(name)) {
          hidden = name;
        } else if (['h1', 'h2', 'h3', 'p', 'div', 'br', 'li', 'pre'].includes(name)) {
          tag = boundary[1] || name === 'br' || name === 'li' ? 'p' : name;
        }
        continue;
      }
      if (hidden || !part.trim()) continue;
      const plain = part.replace(/&(lt|gt|amp|quot|apos);/g, (_, e) => entities[e]);
      frame.append(node(tag, '', plain));
    }
    if (!frame.childElementCount) frame.append(node('p', '', 'Página sem texto visível.'));
    if (parts.length === limit) frame.append(node('p', '', 'Prévia limitada. Abra o texto completo em Código.'));
  }
  function external(path) {
    if (!/^https?:\/\//i.test(path)) return null;
    const url = new URL(path);
    if (url.username || url.password) throw Error('Use um endereço sem credenciais.');
    return url.href;
  }
  Z.register('web', (body, params = {}) => {
    body.classList.add('ax-app', 'ax-web');
    const storageKey = 'zyos.web.favoritos.v1';
    const home = 'zyos://inicio';
    const entries = [];
    let cursor = -1, generation = 0, gameKey;
    const address = node('input');
    address.id = 'web-address';
    address.setAttribute('aria-label', 'Endereço');
    address.maxLength = 1024;
    address.spellcheck = false;
    const previous = btn('←', () => go(-1), 'Voltar');
    const next = btn('→', () => go(1), 'Avançar');
    const pin = btn('☆', toggle, 'Favoritar');
    const favorites = node('select');
    favorites.setAttribute('aria-label', 'Favoritos');
    const frame = node('article', 'ax-screen');
    frame.id = 'web-content';
    frame.tabIndex = 0;
    const status = node('small');
    status.setAttribute('role', 'status');
    const initial = recorded(() => JSON.parse(localStorage.getItem(storageKey)));
    const links = new Set(Array.isArray(initial) ? initial.slice(0, 20).filter(v => typeof v === 'string' && v.length <= 1024) : []);
    function refresh() {
      const pinned = links.has(entries[cursor]);
      pin.textContent = pinned ? '★' : '☆';
      pin.title = pinned ? 'Remover dos favoritos' : 'Favoritar';
      pin.setAttribute('aria-label', pin.title);
      pin.setAttribute('aria-pressed', String(pinned));
      pin.disabled = !entries[cursor];
      favorites.replaceChildren(new Option('Favoritos (' + links.size + ')', ''));
      for (const link of links) favorites.add(new Option(link, link));
      previous.disabled = cursor <= 0;
      next.disabled = cursor >= entries.length - 1;
    }
    function toggle() {
      const path = entries[cursor];
      if (!links.delete(path)) {
        if (links.size >= 20) return Z.notify('Limite de 20 favoritos.');
        links.add(path);
      }
      try { localStorage.setItem(storageKey, JSON.stringify([...links])); }
      catch { Z.notify('Favoritos disponíveis somente nesta janela.'); }
      refresh();
    }
    function go(delta) {
      if (entries[cursor + delta] !== undefined) {
        cursor += delta;
        visit(entries[cursor], false);
      }
    }
    async function visit(raw, push = true) {
      const path = raw.trim() || home;
      let url;
      try {
        if (path.length > address.maxLength) throw Error('Endereço longo demais.');
        url = external(path);
      } catch {
        address.value = entries[cursor] || home;
        Z.notify('Use um endereço válido de até 1.024 caracteres, sem credenciais.');
        return;
      }
      const id = ++generation;
      if (push && entries[cursor] !== path) {
        entries.splice(cursor + 1);
        entries.push(path);
        if (entries.length > 80) entries.shift();
        cursor = entries.length - 1;
      }
      address.value = path;
      refresh();
      frame.replaceChildren();
      frame.scrollTop = 0;
      gameKey = null;
      status.textContent = 'Modo local · sem conexões automáticas';
      try {
        if (path === home) {
          frame.append(node('h1', '', 'ZyOS Web'), node('p', 'ax-highlight', 'Página local · disponível offline'),
            node('p', '', 'Abra um texto ou uma página HTML do volume virtual. Para mudar o conteúdo, edite o arquivo em Código.'),
            row(btn('Abrir index.html', () => visit('/index.html')), btn('Arquivos', () => Z.open('files'))),
            node('h2', '', 'Jogos'), btn('Circuito', () => visit('zyos://jogo')));
        } else if (path === 'zyos://jogo') {
          gameKey = circuit(frame);
          status.textContent = 'Use os números de 1 a 9 ou clique nas peças. R reinicia a fase.';
          frame.focus();
        } else if (url) {
          const link = node('a', 'ax-btn', 'Abrir em nova guia');
          link.href = url;
          link.target = '_blank';
          link.rel = 'noopener noreferrer';
          frame.append(node('h2', '', 'Site externo'), node('p', '', link.href), link);
          status.textContent = 'O site será aberto pelo navegador do computador. É necessário acesso à internet.';
        } else {
          if (/^[a-z]+:/i.test(path)) throw Error('Use um arquivo local ou um endereço HTTP ou HTTPS.');
          await fs.ready;
          const file = await fs.get(fs.resolve('/', path));
          if (generation !== id) return;
          if (file?.type !== 'file') throw Error('Arquivo de texto não encontrado.');
          readFile(frame, file);
          status.textContent = 'Leitura local de texto · sem scripts ou recursos externos';
        }
      } catch (error) {
        if (generation === id) frame.replaceChildren(node('p', '', error.message));
      }
    }
    favorites.addEventListener('change', () => { if (favorites.value) visit(favorites.value); });
    address.addEventListener('keydown', ev => { if (ev.key === 'Enter') visit(address.value); });
    body.addEventListener('keydown', ev => {
      if (gameKey && !ev.ctrlKey && !ev.metaKey && !ev.altKey && !ev.target.matches('input,select')) gameKey(ev.key);
    });
    body.append(row(previous, next, btn('Início', () => visit(home)), address, btn('Ir', () => visit(address.value)), pin),
      row(favorites, btn('Jogar', () => visit('zyos://jogo'))), frame, status);
    visit(params.path || home);
    return {
      open: p => { if (p?.path) visit(p.path); },
      focus: () => { if (gameKey) frame.focus(); else { address.focus(); address.select(); } },
      key: ev => {
        if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'l') {
          ev.preventDefault(); address.focus(); address.select();
        }
      }
    };
  });
  function metrics(parent, id, labels) {
    const dl = node('dl', 'ax-metrics');
    dl.id = id;
    const fields = {};
    for (const [name, label] of Object.entries(labels)) {
      const value = fields[name] = node('dd', '', missing);
      dl.append(node('dt', '', label), value);
    }
    parent.append(dl);
    return fields;
  }
  Z.register('system', body => {
    body.classList.add('ax-app');
    const refresh = btn('Atualizar', measure);
    const tasks = btn('Janelas', showTasks);
    const title = node('h2', '', 'ZyOS Web ' + Z.version);
    const panel = node('section', 'ax-panel');
    const main = node('div');
    const taskList = node('div');
    const bar = row(title, node('span', 'ax-end'), refresh, tasks);
    const f = metrics(main, 'system-metrics', {
      time: 'Tempo da página', cores: 'Concorrência informada', cpu: 'Uso da CPU',
      ram: 'Memória estimada', used: 'Uso da origem', quota: 'Cota da origem',
      saved: 'Documentos do ZyOS', apps: 'Janelas do simulador'
    });
    panel.append(main, taskList);
    taskList.hidden = true;
    body.append(bar, panel, node('small', '', 'A memória é uma estimativa do navegador. A cota da origem inclui outros dados deste endereço.'));
    let timer, revision = 0, live = false;
    function tick() {
      if (document.hidden) return;
      f.time.textContent = elapsed();
      f.apps.textContent = String(Z.windows.size);
    }
    async function measure() {
      tick();
      const id = ++revision;
      f.cores.textContent = cpu();
      f.ram.textContent = memory();
      const [stats, estimate] = await Promise.all([
        fs.stats().catch(() => null),
        Promise.resolve().then(() => navigator.storage?.estimate?.()).catch(() => null)
      ]);
      if (id !== revision) return;
      f.used.textContent = bytes(estimate?.usage);
      f.quota.textContent = bytes(estimate?.quota);
      f.saved.textContent = stats ? stats.files + ' arquivos · ' + bytes(stats.bytes) + ' UTF-8 · ' + mode() : missing;
      if (!taskList.hidden) listTasks();
    }
    function listTasks() {
      taskList.replaceChildren(node('h3', '', 'Janelas do simulador'));
      for (const [id, win] of Z.windows) {
        const entry = row(node('span', '', Z.apps[id]), node('small', '', win.minimized ? 'Minimizada' : 'Aberta'));
        if (id !== 'system') {
          entry.append(node('span', 'ax-end'), btn('Ativar', () => Z.open(id), 'Ativar ' + Z.apps[id]),
            btn('Fechar', async () => { await Z.close(id); listTasks(); }, 'Fechar ' + Z.apps[id]));
        }
        taskList.append(entry);
      }
    }
    function showTasks() {
      main.hidden = !main.hidden;
      taskList.hidden = !main.hidden;
      tasks.textContent = main.hidden ? 'Monitor' : 'Janelas';
      if (main.hidden) listTasks();
      else measure();
    }
    function active(value) {
      if (value === live) return;
      live = value;
      clearInterval(timer);
      if (value) {
        measure();
        timer = setInterval(tick, 1000);
      }
    }
    // O shell sinaliza a troca de foco e o encerramento da janela.
    active(true);
    return {active, close: () => { active(false); revision++; }};
  });

  Z.register('security', body => {
    body.classList.add('ax-app');
    const panel = node('section', 'ax-panel');
    body.append(row(node('h2', '', 'Segurança e privacidade'), node('span', 'ax-end'), btn('Verificar', check)), panel);
    const f = metrics(panel, 'security-status', {
      scope: 'Execução', secure: 'Contexto seguro', storage: 'Volume virtual',
      retention: 'Proteção contra descarte', encryption: 'Criptografia dos dados'
    });
    const note = node('p');
    note.setAttribute('role', 'status');
    panel.append(note,
      node('p', '', 'O navegador decide quanto tempo mantém os dados. Exporte documentos importantes antes de mudar de perfil ou limpar dados.'),
      node('p', '', 'O simulador não verifica antivírus, permissões do sistema operacional ou a segurança de outros sites.'));
    let generation = 0;
    async function check() {
      const id = ++generation;
      f.scope.textContent = location.protocol === 'file:' ? 'Arquivo local' : 'Página Web · ' + location.origin;
      f.secure.textContent = typeof window.isSecureContext === 'boolean' ? (window.isSecureContext ? 'Sim' : 'Não') + ' · isSecureContext' : missing;
      f.encryption.textContent = 'Sem criptografia pelo simulador';
      note.textContent = 'Consultando o navegador…';
      const [readable, persisted] = await Promise.all([
        fs.stats().then(() => true, () => false),
        Promise.resolve().then(() => navigator.storage?.persisted?.()).catch(() => undefined)
      ]);
      if (generation !== id) return;
      f.storage.textContent = readable ? mode() + ' · leitura confirmada' : 'Falha de leitura';
      f.retention.textContent = typeof persisted === 'boolean' ? (persisted ? 'Concedida pelo navegador à origem' : 'Sem garantia de retenção') : missing;
      note.textContent = 'Última consulta em ' + clock() + '.';
      log('Privacidade · ' + f.storage.textContent);
    }
    check();
  });

  function videoTest() {
    const canvas = node('canvas');
    canvas.width = canvas.height = 1;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw Error('Canvas 2D indisponível.');
    ctx.fillStyle = '#368bcc';
    ctx.fillRect(0, 0, 1, 1);
    const actual = ctx.getImageData(0, 0, 1, 1).data;
    const match = actual[0] === 54 && actual[1] === 139 && actual[2] === 204 && actual[3] === 255;
    return 'Área da página · ' + innerWidth + ' × ' + innerHeight + ' px CSS\nEscala de pixels · ' +
      devicePixelRatio + '\nCanvas 2D · ' + (match ? 'leitura de pixel conferida' : 'cor divergente');
  }
  async function storageTest() {
    const data = await fs.stats();
    return mode() + ' · leitura\n' + data.files + ' arquivos · ' + data.dirs + ' pastas\n' +
      bytes(data.bytes) + ' de texto UTF-8' + (fs.problem ? '\n' + fs.problem : '');
  }
  function inspectFile(frame) {
    const select = node('select');
    select.setAttribute('aria-label', 'Arquivo para inspeção');
    const summary = node('p');
    const preview = node('pre', 'ax-hex');
    let revision = 0;
    async function load() {
      const id = ++revision;
      try {
        const file = await fs.get(select.value);
        if (id !== revision) return;
        if (!file) throw Error('Arquivo não encontrado.');
        const data = new TextEncoder().encode(file.body);
        const words = file.body.match(/\S+/gu)?.length || 0;
        summary.textContent = bytes(data.length) + ' · ' + words + ' palavras · prévia de até 512 bytes';
        const lines = ['POS    HEX                                  ASCII'];
        for (let i = 0; i < Math.min(512, data.length); i += 12) {
          const line = [...data.slice(i, i + 12)];
          const hex = line.map(n => n.toString(16).toUpperCase().padStart(2, '0')).join(' ');
          const ascii = line.map(n => n < 32 || n > 126 ? '.' : String.fromCharCode(n)).join('');
          lines.push(i.toString(16).toUpperCase().padStart(4, '0') + '   ' + hex.padEnd(37, ' ') + ascii);
        }
        preview.textContent = lines.join('\n');
      } catch (e) { summary.textContent = e.message; preview.textContent = ''; }
    }
    frame.append(select, summary, preview);
    select.addEventListener('change', load);
    fs.all().then(items => {
      for (const item of items) if (item.type === 'file') select.add(new Option(item.path, item.path));
      if (select.length) load();
      else {
        select.disabled = true;
        summary.textContent = 'Crie um arquivo para inspecionar.';
      }
    }).catch(e => { summary.textContent = e.message; });
  }
  Z.register('tools', body => {
    body.classList.add('ax-app');
    const tabs = row();
    const frame = node('section', 'ax-screen');
    const output = node('pre');
    output.id = 'tools-log';
    output.setAttribute('role', 'status');
    let revision = 0, dispose;
    const actions = {
      'Vídeo': () => report(videoTest),
      'Teclado': () => {
        const key = btn('Pressione uma tecla', () => key.focus());
        key.addEventListener('keydown', e => {
          if (e.key !== 'Tab') {
            output.textContent = 'Última tecla · ' + e.key + '\nCódigo físico · ' + (e.code || missing);
            log('Teclado · evento recebido');
          }
        });
        frame.append(key);
        key.focus();
      },
      'Armazenamento': () => report(storageTest),
      'Registros': () => { output.textContent = diagnosticLog.join('\n') || 'Nenhuma verificação registrada nesta sessão.'; },
      'Inspeção': () => inspectFile(frame),
      'Calculadora': () => calculator(frame),
      'Calendário': () => calendar(frame),
      'Mídia': () => media(frame)
    };
    function choose(label, active) {
      if (dispose) dispose();
      revision++;
      for (const button of tabs.children) button.setAttribute('aria-pressed', String(button === active));
      frame.replaceChildren(node('h2', '', label), output);
      output.textContent = '';
      dispose = actions[label]();
    }
    function report(test) {
      const id = revision;
      Promise.resolve().then(test).catch(e => 'Falha · ' + e.message).then(result => {
        log(result.split('\n')[0]);
        if (id === revision) output.textContent = result;
      });
    }
    for (const label of Object.keys(actions)) {
      const tab = btn(label, () => choose(label, tab));
      tabs.append(tab);
    }
    body.append(tabs, frame, node('small', '', 'Verificações locais. O histórico guarda até 40 resultados desta sessão, sem registrar o texto digitado.'));
    choose('Vídeo', tabs.firstChild);
    return {close: () => { revision++; if (dispose) dispose(); }};
  });

  function calculator(frame) {
    const field = label => {
      const input = node('input');
      input.setAttribute('aria-label', label);
      input.inputMode = 'decimal';
      input.placeholder = label;
      input.maxLength = 24;
      return input;
    };
    const left = field('Primeiro número');
    const right = field('Segundo número');
    const operator = node('select');
    operator.setAttribute('aria-label', 'Operação');
    for (const op of ['+', '−', '×', '÷']) operator.add(new Option(op, op));
    const result = node('output');
    function compute() {
      const numbers = [left, right].map(input => {
        const s = input.value.trim().replace(',', '.');
        return /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(s) ? Number(s) : NaN;
      });
      const [a, b] = numbers;
      if (!numbers.every(Number.isFinite)) result.textContent = 'Digite dois números decimais.';
      else if (operator.value === '÷' && b === 0) result.textContent = 'A divisão por zero é indefinida.';
      else {
        const value = {'+': a + b, '−': a - b, '×': a * b, '÷': a / b}[operator.value];
        result.textContent = value.toLocaleString('pt-BR', {maximumSignificantDigits: 15});
      }
    }
    const fields = row(left, operator, right, btn('Calcular', compute));
    fields.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.tagName === 'INPUT') compute(); });
    frame.append(fields, result);
    left.focus();
  }

  function calendar(frame) {
    const now = node('span', 'ax-end');
    const label = node('strong');
    const list = node('div', 'ax-month');
    const date = new Date();
    function show(step = 0) {
      date.setDate(1);
      date.setMonth(date.getMonth() + step);
      const end = new Date(date.getFullYear(), date.getMonth() + 1, 0).getDate();
      label.textContent = date.toLocaleDateString('pt-BR', {month: 'long', year: 'numeric'});
      list.replaceChildren(...['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'].map(s => node('strong', '', s)));
      const today = new Date();
      for (let i = 0; i < date.getDay(); i++) list.append(node('span'));
      for (let day = 1; day <= end; day++) {
        const el = node('span', '', day);
        if (today.getDate() === day && today.getMonth() === date.getMonth() && today.getFullYear() === date.getFullYear()) {
          el.setAttribute('aria-current', 'date');
        }
        list.append(el);
      }
    }
    frame.append(row(btn('←', () => show(-1), 'Mês anterior'), label, btn('→', () => show(1), 'Próximo mês'),
      btn('Hoje', () => { date.setTime(Date.now()); show(); }), now), list);
    show();
    now.textContent = clock();
    const timer = setInterval(() => { now.textContent = clock(); }, 1000);
    return () => clearInterval(timer);
  }

  // Galeria efêmera. A troca só acontece após a validação de todos os arquivos.
  function media(frame) {
    const input = node('input');
    input.type = 'file';
    input.multiple = true;
    input.accept = 'image/png,image/jpeg,image/webp,audio/wav,audio/mpeg,video/webm,video/mp4';
    input.setAttribute('aria-label', 'Escolher fotos, áudio ou vídeo');
    const message = node('p');
    message.setAttribute('role', 'status');
    const screen = node('div', 'ax-media');
    const links = row();
    const info = node('p', '', 'Até 8 itens · 32 MiB no total · imagens de até 16 MP. PNG, JPEG, WebP, WAV, MP3, WebM ou MP4. Somente prévia nesta janela.');
    let current = [], closed = false;
    const cleanup = items => {
      for (const {el, url} of items) {
        if (el.pause) el.pause();
        el.removeAttribute('src');
        URL.revokeObjectURL(url);
      }
    };
    function display(index) {
      current.forEach(({el}, i) => {
        if (i !== index && el.pause) el.pause();
        links.children[i].setAttribute('aria-pressed', String(index === i));
      });
      screen.replaceChildren(current[index].el);
    }
    async function preview(file, batch) {
      const data = new Uint8Array(await file.slice(0, 16).arrayBuffer());
      const word = (text, offset = 0) => Array.from(text).every((ch, i) => data[offset + i] === ch.charCodeAt(0));
      const image = word('\x89PNG\r\n\x1a\n') || word('\xff\xd8\xff') || (word('RIFF') && word('WEBP', 8));
      const audio = (word('RIFF') && word('WAVE', 8)) || word('ID3') || (data[0] === 255 && (data[1] & 224) === 224);
      const video = word('ftyp', 4) || word('\x1a\x45\xdf\xa3');
      if (!(image || audio || video)) throw Error('Formato desconhecido.');
      if (closed) throw Error('Visualização encerrada.');
      const el = node(image ? 'img' : audio ? 'audio' : 'video');
      const url = URL.createObjectURL(file);
      batch.push({el, url});
      if (image) {
        el.alt = file.name;
        el.src = url;
        await el.decode();
        if (el.naturalWidth * el.naturalHeight > 16000000) throw Error('A imagem excede 16 MP.');
      } else {
        el.controls = true;
        el.preload = 'metadata';
        await new Promise((ok, fail) => {
          const limit = setTimeout(() => fail(Error('Tempo de leitura esgotado.')), 6000);
          el.onloadedmetadata = () => { clearTimeout(limit); ok(); };
          el.onerror = () => { clearTimeout(limit); fail(Error('Formato incompatível com este navegador.')); };
          el.src = url;
        });
      }
    }
    input.addEventListener('change', async () => {
      const files = Array.from(input.files);
      if (!files.length) return;
      input.disabled = true;
      const batch = [];
      try {
        if (files.length > 8 || files.some(f => !f.size) || files.reduce((sum, f) => sum + f.size, 0) > 32 * 1024 * 1024) {
          throw Error('Há itens vazios ou os limites foram excedidos.');
        }
        message.textContent = 'Verificando…';
        for (const file of files) await preview(file, batch);
        if (closed) { cleanup(batch); return; }
        cleanup(current);
        current = batch;
        links.replaceChildren(...files.map((f, i) => btn(f.name, () => display(i))));
        display(0);
        message.textContent = batch.length + ' aceitos · 0 recusados';
      } catch (error) {
        cleanup(batch);
        message.textContent = '0 aceitos · ' + files.length + ' recusados · ' + current.length + ' mantidos. ' + error.message;
      } finally { input.disabled = false; input.value = ''; }
    });
    frame.append(input, info, message, links, screen);
    return () => { closed = true; cleanup(current); };
  }
})();
