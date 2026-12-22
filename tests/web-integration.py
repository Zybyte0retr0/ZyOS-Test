#!/usr/bin/env python3
"""Testes de caixa-preta do HTML oficial e da saída para Pages, com perfis descartáveis."""
import argparse
import hashlib
import json
import os
import sys
import tempfile
import threading
import traceback
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / 'ZyOS.html'
PAGES = ROOT / 'dist/pages/index.html'
APPS = dict(files='Arquivos', web='Navegador', term='Terminal', code='Código',
            notes='Notas', settings='Configurações', system='Sistema', tools='Toolkit', security='Segurança')
SIZES = [(1024, 768), (1366, 768), (1920, 1080)]
RETIRED = ('academy', 'study', 'library')
FOLDER = '/Revisão local'
PATH = FOLDER + '/Diário.txt'
MOVED = FOLDER + '/Versão dois.txt'
BODY = 'Programação > café & chá\nExecutar às 14h'
EDITED = 'Programação > café & chá\nRevisado às 16h'


@contextmanager
def site():
    """O servidor expõe unicamente o index, nunca o repositório nem os perfis."""
    class Page(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != '/ZyOS-Test/':
                self.send_error(404)
                return
            data = PAGES.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(('127.0.0.1', 0), Page) as server:
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/ZyOS-Test/'
        finally:
            server.shutdown()
            t.join()


def window(app):
    return f'.window[data-id="{app}"]'


def launch(p, app):
    p.click('#start')
    p.click(f'#grid button[data-app="{app}"]')
    expect(p.locator('#menu')).to_be_hidden()
    expect(p.locator(window(app))).to_be_visible()


def close(p, app):
    p.click(window(app) + ' .close')
    expect(p.locator(window(app))).to_have_count(0)


def cmd(p, text):
    p.fill('#termin', text)
    p.press('#termin', 'Enter')
    p.wait_for_function("!document.querySelector('#termin').readOnly")
    return p.inner_text('#termout')


def ready(p):
    p.wait_for_function("document.querySelector('#session:not([inert])') && window.ZyFS")
    p.evaluate('ZyFS.ready')
    expect(p.locator('#boot')).to_be_hidden()
    expect(p.locator('#start')).to_be_visible()


def state(p, path, body):
    p.wait_for_function("async ([path,text]) => (await ZyFS.get(path))?.body === text", arg=[path, body])
    return p.evaluate('path => ZyFS.get(path)', path)


def shot(p, name):
    size = p.viewport_size
    file = f"web-{args.browser}-{size['width']}x{size['height']}-{name}.png"
    p.screenshot(path=out/file)
    report['capturas'].append(file)


def front(p, selector):
    # O evento resize chega no próximo quadro em alguns runners headless.
    p.wait_for_function("""selector=>{
      const e=document.querySelector(selector);
      if(!e) return false;
      let r=e.getBoundingClientRect();
      return r.width>0 && r.height>0 && r.top>=0 && r.left>=0 &&
             r.bottom<=innerHeight+1 && r.right<=innerWidth+1 &&
             e.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2))
    }""",arg=selector,timeout=3000)


def visual(p):
    assert not p.evaluate('navigator.onLine')
    assert 'simulador' in p.locator('#boot').text_content().lower()
    assert p.evaluate('ZyFS.persistent')
    assert not p.locator('.window').count()
    desktop = p.locator('#shortcuts button[data-app]')
    assert desktop.evaluate_all('es=>es.map(e=>e.dataset.app)') == ['files','web','code','term','notes']
    report['geometria'] = []
    for width, height in SIZES:
        p.set_viewport_size(dict(width=width, height=height))
        p.mouse.move(width-50, 150)
        for selector in ['#start', '#brand', '#switcher', '#volume']:
            front(p, selector)
        bar = p.locator('#taskbar').bounding_box()
        assert abs(bar['y']+bar['height']-height) <= 1
        shot(p, 'tactical-desktop')
        p.click('#start')
        p.wait_for_function('document.activeElement.id==="search"')
        expect(p.locator('#grid button[data-app]')).to_have_count(9)
        assert p.locator('#grid button[data-app]').evaluate_all('es=>es.map(e=>e.dataset.app)') == list(APPS)
        for app in APPS:
            front(p, f'#grid button[data-app="{app}"]')
        menu = p.locator('#menu').bounding_box()
        assert abs(menu['x']+menu['width']/2-width/2) < 4
        assert menu['y']+menu['height'] <= bar['y']+1
        if width == 1024:
            assert abs(bar['height']-56) <= 5
            assert abs(menu['width']-564) <= 30 and abs(menu['height']-552) <= 35
        report['geometria'].append({'tela':[width,height], 'iniciar':menu, 'barra':bar})
        shot(p, 'tactical-iniciar')
        p.keyboard.press('Escape')
        expect(p.locator('#menu')).to_be_hidden()
        launch(p,'files')
        p.wait_for_selector('.file-row')
        front(p,window('files')+' .close')
        shot(p,'tactical-arquivos')
        close(p,'files')
    p.set_viewport_size(dict(width=1024, height=768))


def apps(p):
    report['apps'] = {}
    for app, title in APPS.items():
        launch(p, app)
        body = p.locator(window(app)+' .body')
        assert body.locator('*').count(), title
        front(p, window(app)+' .close')
        shot(p, 'tactical-'+app)
        if app=='settings':
            p.click('[data-page=about]')
            text = body.inner_text().lower()
            assert all(part in text for part in ['simulador', 'cezbyte', 'zybyte_retr0']), text
        close(p, app)
        p.keyboard.press('F1')
        p.fill('#search', title)
        p.press('#search','Enter')
        expect(p.locator(window(app))).to_be_visible()
        expect(p.locator('#menu')).to_be_hidden()
        close(p, app)
        report['apps'][app] = ['grade','busca por teclado']


def removed(p):
    source = HTML.read_text(encoding='utf8').lower()
    for key in ('win-academy','academycourses','renderacademy','win-study','renderstudyitems',
                'study_storage_key','win-library','open library','cyber intelligence edition','blackarch'):
        assert key not in source, key
    p.evaluate("""() => {
      localStorage.setItem('zyos-study-items-v1','[{"title":"legado sintético"}]');
      localStorage.setItem('zyos-session',JSON.stringify({windows:['study','academy','library','notes']}));
    }""")
    p.reload()
    ready(p)
    assert p.evaluate("localStorage.getItem('zyos-study-items-v1')") == '[{"title":"legado sintético"}]'
    assert all(old not in p.evaluate("Object.keys(Z.apps)") for old in RETIRED)
    p.click('#start')
    for search in ('Academia','Estudos','Library'):
        p.fill('#search',search)
        expect(p.locator('#grid button[data-app]')).to_have_count(0)
    p.keyboard.press('Escape')
    launch(p,'term')
    for old in RETIRED:
        cmd(p, 'open '+old)
        assert p.locator('.window').count()==1
    close(p,'term')
    launch(p,'notes')
    close(p,'notes')


def windows(p):
    launch(p,'term')
    w = p.locator(window('term'))
    rect = w.bounding_box()
    bar = w.locator('.titlebar').bounding_box()
    x,y = bar['x'] + bar['width']/2, bar['y']+bar['height']/2
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x+44,y+28,steps=4)
    p.mouse.up()
    moved = w.bounding_box()
    edge = w.locator('[data-edge=se]').bounding_box()
    assert edge and edge["width"] > 0 and edge["height"] > 0, edge
    p.mouse.move(edge['x']+edge['width']/2,edge['y']+edge['height']/2)
    p.mouse.down()
    p.mouse.move(edge['x']-45,edge['y']-60,steps=5)
    p.mouse.up()
    sized = w.bounding_box()
    assert sized["width"]<moved["width"] and sized["height"]<moved["height"], (moved,sized,edge)
    moved = sized
    assert moved['x']-rect['x'] > 30 and moved['y']-rect['y'] > 15, [rect,moved]
    w.locator('.maximize').click()
    maximized = w.bounding_box()
    assert maximized['width'] > moved['width']
    w.locator('.minimize').click()
    expect(w).to_be_hidden()
    p.click('button[data-task=term]')
    expect(w).to_be_visible()
    assert w.bounding_box() == maximized
    w.locator('.maximize').click()
    assert w.bounding_box() == moved
    p.keyboard.press('Alt+ArrowLeft')
    assert abs(w.bounding_box()['width']-512)<20
    launch(p,'files')
    counts = p.evaluate("""async () => {
      const ids = ['term','files'];
      let count=0, last;
      for(let i=0;i<500;i++){
        const app=ids[i%2];
        await Z.open(app);
        let el=document.querySelector('.window[data-id="'+app+'"]');
        let z=getComputedStyle(el).zIndex;
        const other=document.querySelector('.window[data-id="'+ids[1-i%2]+'"]');
        if(el!==last && (+z>+getComputedStyle(other).zIndex || el.matches(':focus-within')))count++;
        last=el;
      }
      return [count,document.querySelectorAll('.window').length,Z.windows.size]
    }""")
    assert counts==[500,2,2], counts
    p.click('#start')
    for sel in ['#search','#power','#start','#grid [data-app=files]']:
        front(p,sel)
    shot(p,'500-focos')
    p.keyboard.press('Escape')
    p.set_viewport_size(dict(width=760,height=540))
    for op in ['.maximize','.close']:
        front(p,window('files')+' '+op)
    p.set_viewport_size(dict(width=1024,height=768))
    close(p,'files')
    close(p,'term')
    p.keyboard.press('F1')
    expect(p.locator('#search')).to_be_focused()
    p.keyboard.press('Tab')
    assert p.evaluate("document.activeElement.matches('button:focus-visible')")
    assert p.evaluate("matchMedia('(prefers-reduced-motion:reduce)').matches")
    p.keyboard.press('Tab')
    expect(p.locator('#grid [data-app=web]')).to_be_focused()
    p.keyboard.press('Enter')
    expect(p.locator(window('web'))).to_be_visible()
    close(p,'web')
    p.mouse.click(700,500,button='right')
    expect(p.locator('#context')).to_be_visible()
    p.keyboard.press('Escape')
    expect(p.locator('#context')).to_be_hidden()


def theme(p):
    def choose(name):
        launch(p,'settings')
        p.click(f'[data-theme="{name}"]')
        close(p,'settings')
    def accent():
        return p.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim().toLowerCase()")
    def bg():
        return p.locator('#waves').evaluate('el=>el.toDataURL()')
    default = bg()
    choose('oceano')
    assert accent()=='#6cd5ff' and bg()!=default
    for width,height in SIZES:
        p.set_viewport_size(dict(width=width,height=height))
        shot(p,'oceano-desktop')
        p.click('#start')
        shot(p,'oceano-iniciar')
        p.keyboard.press('Escape')
        launch(p,'files')
        p.wait_for_selector('.file-row')
        shot(p,'oceano-arquivos')
        close(p,'files')
    p.set_viewport_size(dict(width=1024,height=768))
    launch(p,'settings')
    p.click('[data-page=wall]')
    p.click('#personal')
    expect(p.locator('#landscape')).to_be_visible()
    shot(p,'oceano-papel')
    close(p,'settings')
    def personal():
        # Compare a camada da imagem, sem misturar atalhos ou foco da janela.
        image=p.locator('#landscape')
        expect(image).to_be_visible()
        return image.evaluate("""async el=>{
            await el.decode();
            const c=document.createElement('canvas'), s=getComputedStyle(el);
            c.width=el.naturalWidth; c.height=el.naturalHeight;
            c.getContext('2d').drawImage(el,0,0);
            return [c.toDataURL(),s.width,s.height,s.objectFit,s.objectPosition,
                    s.filter,s.opacity,s.mixBlendMode,s.transform];
        }""")
    before = personal()
    choose('tactical')
    assert accent()=='#ffce32'
    assert personal()==before
    p.reload()
    ready(p)
    assert personal()==before and accent()=='#ffce32'
    p.click('#start')
    shot(p,'tactical-pessoal-iniciar')
    p.keyboard.press('Escape')
    launch(p,'settings')
    p.click('[data-page=wall]')
    p.click('#builtin')
    close(p,'settings')
    expect(p.locator('#landscape')).to_be_hidden()
    assert bg()==default


def monitor(p):
    p.evaluate("""() => {
      let start=window.setInterval, end=window.clearInterval;
      const timers=window._testTimers=new Set();
      window.setInterval=(...a)=>{let n=start(...a);timers.add(n);return n};
      window.clearInterval=id=>{timers.delete(id);end(id)};
    }""")
    report['monitor'] = []
    for unavailable in (False, True, True):
        if unavailable:
            p.evaluate("""() => {
              for (let name of ['deviceMemory','hardwareConcurrency','storage'])
                Object.defineProperty(navigator,name,{value:undefined,configurable:true});
            }""")
        launch(p,'system')
        expect(p.locator('#system-metrics')).to_contain_text('UTF-8')
        fields = p.locator('#system-metrics dd').all_text_contents()
        assert len(fields)==8 and fields[2]=='Indisponível'
        if unavailable:
            assert all(x=='Indisponível' for x in fields[1:6]),fields
            shot(p,'monitor-sem-apis')
        elif p.evaluate('navigator.hardwareConcurrency'):
            assert 'processadores lógicos' in fields[1]
        assert p.evaluate('_testTimers.size') == 1
        close(p,'system')
        assert p.evaluate('_testTimers.size') == 0
        report['monitor'].append(fields)
    p.reload()
    ready(p)


def shared_path(p):
    launch(p,'term')
    cmd(p, f'mkdir "{FOLDER}"')
    assert 'Revisão local' in cmd(p,'ls')
    close(p,'term')
    launch(p,'notes')
    expect(p.locator('#notes-title')).to_have_value('notas.txt')
    p.click('#notes-new')
    p.select_option('#notes-folder', FOLDER)
    p.fill('#notes-title','Diário.txt')
    p.fill('#notes-text',BODY)
    p.click('#notes-save')
    original = state(p, PATH, BODY)
    close(p,'notes')
    launch(p,'files')
    p.dblclick(f'.file-row[data-path="{FOLDER}"]')
    p.click(f'.file-row[data-path="{PATH}"]')
    p.click('#files-code')
    expect(p.locator('#code-text')).to_have_value(BODY)
    p.fill('#code-text',EDITED)
    p.press('#code-text','Control+s')
    changed = state(p, PATH, EDITED)
    assert changed['rev']>original['rev'] and changed['id']==original['id']
    close(p,'code')
    launch(p,'term')
    assert EDITED in cmd(p,f'cat "{PATH}"')
    close(p,'term')
    p.click(f'.file-row[data-path="{PATH}"]')
    p.once('dialog',lambda d: d.accept('Versão dois.txt'))
    p.click('#files-rename')
    expect(p.locator(f'.file-row[data-path="{MOVED}"]')).to_be_visible()
    expect(p.locator(f'.file-row[data-path="{PATH}"]')).to_have_count(0)
    shot(p,'arquivo-renomeado')
    close(p,'files')
    launch(p,'term')
    listing = cmd(p, f'ls "{FOLDER}"')
    assert 'Versão dois.txt' in listing and 'Diário.txt' not in listing
    assert EDITED in cmd(p,f'cat "{MOVED}"')
    shot(p,'terminal-documento')
    close(p,'term')
    p.click('#start')
    p.click('#power')
    p.click('#shutdown')
    expect(p.locator('#restart')).to_be_visible()


def restored(p):
    ready(p)
    assert p.evaluate('ZyFS.persistent')
    state(p, MOVED, EDITED)
    assert not p.evaluate('path=>ZyFS.get(path)',PATH)
    launch(p,'files')
    p.dblclick(f'.file-row[data-path="{FOLDER}"]')
    p.dblclick(f'.file-row[data-path="{MOVED}"]')
    expect(p.locator('#notes-text')).to_have_value(EDITED)
    shot(p,'reabertura-notas')
    close(p,'notes')
    close(p,'files')


def temporary(p):
    p.add_init_script("""Object.defineProperty(window,'indexedDB',
      {get(){throw new DOMException('Teste de indisponibilidade','SecurityError')}})""")
    p.reload()
    ready(p)
    assert not p.evaluate('ZyFS.persistent')
    launch(p,'notes')
    expect(p.locator('#notes-title')).to_have_value('notas.txt')
    p.fill('#notes-text',BODY)
    p.click('#notes-save')
    state(p, '/notas.txt', BODY)
    assert 'tempor' in p.inner_text('#notes-status').lower()
    expect(p.locator('#notes-text')).to_have_value(BODY)
    shot(p,'temporario-notas')


def http(p):
    ready(p)
    launch(p,'term')
    assert 'ZyOS Web' in cmd(p,'version')
    assert p.evaluate('ZyFS.persistent')
    assert not p.evaluate('path=>ZyFS.get(path)',MOVED)
    shot(p,'subdiretorio')
    close(p,'term')


def stage(label, action, p):
    print(label, flush=True)
    try:
        action(p)
    except Exception as exc:
        report['casos'][label] = 'FALHOU'
        report['falha'] = f'{traceback.extract_tb(exc.__traceback__)[-1].line} · {type(exc).__name__}: {exc}'
        report['tela'] = p.locator('body').inner_text()[:1500]
        shot(p, 'falha-'+label.split()[0])
        raise
    report['casos'][label] = 'APROVADO'
    save()


def save():
    (out/'resultado.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


def validate():
    assert HTML.read_bytes()==PAGES.read_bytes(), 'A saída estática diverge da oficial'
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as temp, site() as url:
        engine = getattr(pw,args.browser)
        binary = os.environ.get(args.browser.upper()+'_EXECUTABLE')
        errors = report['erros']
        for mode in ['file', 'reopen', 'http']:
            ctx = engine.launch_persistent_context(
                user_data_dir=temp, executable_path=binary, offline=mode!='http',
                viewport={'width':1024,'height':768}, headless=True,
                reduced_motion='no-preference' if mode=='file' else 'reduce')
            report['versao'] = ctx.browser.version
            p=ctx.pages[0] if ctx.pages else ctx.new_page()
            p.set_default_timeout(8000)
            p.on('pageerror', lambda e:errors.append(str(e)))
            p.on('console',lambda m: errors.append(m.text) if m.type=='error' else None)
            p.on('requestfailed',lambda req:errors.append(f'{req.failure} {req.url[:120]}'))
            p.on('response',lambda r:errors.append(str(r.status)+' '+r.url[:120]) if r.status>=400 else None)
            def guard(route):
                if route.request.url == url:
                    route.continue_()
                else:
                    errors.append('Requisição externa '+route.request.url[:120])
                    route.abort()
            p.route('http*://**/*',guard)
            try:
                if mode=='http':
                    p.goto(url)
                    stage('WEB-02',http,p)
                elif mode=='file':
                    p.goto(HTML.as_uri())
                    shot(p,'boot')
                    if p.locator('#skip').is_visible():
                        p.click('#skip',timeout=1500)
                    ready(p)
                    p.emulate_media(reduced_motion='reduce')
                    stage('WEB-01 UI-01',visual,p)
                    stage('APP-01',apps,p)
                    stage('REM-01 REM-02',removed,p)
                    stage('WEB-05 UI-03',windows,p)
                    stage('MON-01',monitor,p)
                    stage('UI-02',theme,p)
                    stage('APP-02',shared_path,p)
                else:
                    p.goto(HTML.as_uri())
                    stage('WEB-03',restored,p)
                    stage('WEB-04',temporary,p)
            finally:
                ctx.close()
        report['casos']['WEB-07'] = 'FALHOU' if errors else 'APROVADO'
        assert not errors, errors


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'dist/web-tests')
    parser.add_argument('--browser',choices=['chromium','firefox','webkit'],default='chromium')
    args=parser.parse_args()
    out=args.output/args.browser
    out.mkdir(parents=True,exist_ok=True)
    report=dict(navegador=args.browser, playwright=version('playwright'), casos={}, capturas=[], erros=[],
                html_sha256=hashlib.sha256(HTML.read_bytes()).hexdigest())
    try:
        validate()
        report['resultado']='APROVADO'
    except Exception:
        report['resultado']='FALHOU'
        traceback.print_exc()
        sys.exit(1)
    finally:
        save()
        print(report['resultado'],out/'resultado.json')
