#!/usr/bin/env python3
"""Prova complementar com Firefox ESR real, API WebDriver BiDi e perfil descartável."""
import argparse
import base64
import hashlib
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from websockets.sync.client import connect

HTML = Path(__file__).resolve().parents[1] / 'ZyOS.html'


@contextmanager
def firefox(binary, profile):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen([binary, '--headless', '--no-remote', '--profile', profile,
                                '--remote-debugging-port', str(port), 'about:blank'],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic()+45
        while process.poll() is None:
            try:
                ws = connect(f'ws://127.0.0.1:{port}/session', open_timeout=5, max_size=16*1024*1024)
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(.1)
        else:
            raise RuntimeError('O processo do Firefox terminou antes de iniciar o servidor BiDi')
        with ws:
            yield ws
    finally:
        process.terminate()
        try:
            process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def check(ws, out, report):
    seq = 0

    def command(method, **params):
        nonlocal seq
        seq += 1
        ws.send(json.dumps(dict(id=seq, method=method, params=params)))
        while True:
            packet = json.loads(ws.recv(timeout=60))
            if packet['type'] == 'event':
                if packet['params']['level'] == 'error':
                    report['erros'].append(packet['params']['text'])
                continue
            if packet['id'] != seq or packet['type'] != 'success':
                raise RuntimeError(packet)
            return packet['result']

    def js(expression):
        result = command('script.evaluate', target={'context':page}, expression=expression, awaitPromise=True)
        if result['type'] != 'success':
            raise RuntimeError(result.get('exceptionDetails',{}).get('text'))
        return result['result'].get('value')

    def wait(expression):
        deadline = time.monotonic()+20
        while not js(expression):
            if time.monotonic() >= deadline:
                raise TimeoutError(expression)
            time.sleep(.08)

    def shot(name):
        image = command('browsingContext.captureScreenshot', context=page)
        dest = out / f'web-firefox-{width}x{height}-{name}.png'
        dest.write_bytes(base64.b64decode(image['data']))
        report['capturas'].append(dest.name)

    def click(query):
        wait(f'document.querySelector({query!r})?.getClientRects().length > 0')
        js(f'document.querySelector({query!r}).click()')

    caps = command('session.new', capabilities={})['capabilities']
    report['versao'] = caps['browserVersion']
    page = command('browsingContext.getTree')['contexts'][0]['context']
    command('session.subscribe', events=['log.entryAdded'], contexts=[page])
    width,height = 1024,768
    command('browsingContext.setViewport',context=page,viewport=dict(width=width,height=height),devicePixelRatio=1)
    command('browsingContext.navigate',context=page,url=HTML.as_uri(),wait='complete')
    shot('boot')
    wait("document.querySelector('#session:not([inert])') && !!window.ZyFS")
    assert js("ZyFS.persistent"), 'IndexedDB indisponível em file:// no Firefox'
    for width,height in ((1024,768),(1366,768),(1920,1080)):
        command('browsingContext.setViewport',context=page,viewport=dict(width=width,height=height),devicePixelRatio=1)
        wait(f'innerWidth==={width} && innerHeight==={height}')
        shot('tactical-desktop')
        click('#start')
        wait("document.querySelectorAll('#grid button').length===9")
        wait("document.querySelector('#menu').getAnimations().length===0")
        shot('tactical-iniciar')
        click('#grid [data-app=files]')
        wait("!!document.querySelector('.file-row') && document.querySelector('.window').getAnimations().length===0")
        shot('tactical-arquivos')
        click('.window .close')
        wait("!document.querySelector('.window')")
    click('#start')
    click('#grid [data-app=settings]')
    click('[data-theme=oceano]')
    click('.window .close')
    wait("!document.querySelector('.window')")
    shot('oceano-desktop')
    click('#start')
    click('#grid [data-app=notes]')
    wait("document.querySelector('#notes-title')?.value==='notas.txt'")
    js("""(() => {
      const el = document.querySelector('#notes-text');
      el.value='Reabertura no Firefox\\nCompilação';
      el.dispatchEvent(new Event('input',{bubbles:true}));
    })()""")
    click('#notes-save')
    wait("(async()=> (await ZyFS.get('/notas.txt')).body==='Reabertura no Firefox\\nCompilação')()")
    command('browsingContext.reload',context=page,wait='complete')
    wait("document.querySelector('#session:not([inert])') && !!window.ZyFS")
    click('#start')
    click('#grid [data-app=notes]')
    wait("document.querySelector('#notes-text')?.value==='Reabertura no Firefox\\nCompilação'")
    assert js("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim().toLowerCase()==='#6cd5ff'")
    shot('oceano-notas-reabertas')
    command('session.end')
    assert not report['erros'], report['erros']


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--firefox',default=os.getenv('FIREFOX_EXECUTABLE') or shutil.which('firefox-esr') or shutil.which('firefox'))
    parser.add_argument('--output',type=Path,default=HTML.parent/'dist/web-tests')
    args=parser.parse_args()
    if not args.firefox:
        parser.error('Indique o executável com --firefox')
    out=args.output/'firefox-bidi'
    out.mkdir(parents=True,exist_ok=True)
    report=dict(html_sha256=hashlib.sha256(HTML.read_bytes()).hexdigest(),capturas=[],erros=[],resultado='FALHOU')
    try:
        with tempfile.TemporaryDirectory() as profile, firefox(args.firefox,profile) as ws:
            check(ws,out,report)
        report['resultado']='APROVADO'
    finally:
        (out/'resultado.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        print(report['resultado'],out/'resultado.json')
