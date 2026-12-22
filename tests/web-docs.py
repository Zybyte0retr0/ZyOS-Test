#!/usr/bin/env python3
"""Documentos do ZyOS Web. Executa Chromium offline em perfis descartáveis."""
import os
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

HTML = (Path(__file__).resolve().parents[1] / 'ZyOS.html').as_uri()
A = 'Revisão nº 1.txt'
B = 'Revisão nº 2.txt'
C = 'Final São Luís.txt'
ONE = 'Linha um · São Luís\nMúsica e café <b>não é HTML</b>\n'
TWO = "açúcar\n'O irmão' & <p>texto</p>\n\núltima linha"
ERRORS = []


def opened(page):
    page.set_default_timeout(6500)
    page.on('pageerror', lambda e: ERRORS.append(str(e)))
    page.goto(HTML)
    page.wait_for_function('window.ZyFS && !document.querySelector("#session").inert')
    page.evaluate("ZyFS.ready")
    page.keyboard.press('F3')
    expect(page.locator('#notes-status')).to_have_text(re.compile('Salvo|Temporário'))
    return page


@contextmanager
def profile(browser, directory, blocked=False):
    options = {'offline': True, 'reduced_motion': 'reduce',
               'viewport': {'width': 1024, 'height': 768}}
    if os.environ.get('CHROMIUM_EXECUTABLE'):
        options['executable_path'] = os.environ['CHROMIUM_EXECUTABLE']
    context = browser.launch_persistent_context(directory, **options)
    try:
        if blocked:
            context.add_init_script(
                """Object.defineProperty(window,'indexedDB',{get(){
                throw new DOMException('Sem armazenamento','SecurityError')}});""")
        page = opened(context.pages[0])
        assert page.evaluate('ZyFS.persistent') != blocked
        yield page
    finally:
        context.close()


def note(p, title):
    return p.locator(f'.doc-item[data-path="/{title}"]')


def get(p, title):
    return p.evaluate('path=>ZyFS.get(path)', '/' + title)


def saved(p, title, body):
    p.wait_for_function('async ([path,body])=>(await ZyFS.get(path))?.body===body',
                        arg=['/' + title, body])
    return get(p, title)


def create(p, title, text, keyboard=False):
    p.click('#notes-new')
    p.fill('#notes-title', title)
    p.fill('#notes-text', text)
    if keyboard:
        p.press('#notes-text', 'Control+s')
    else:
        p.click('#notes-save')
    return saved(p, title, text)


def first_session(p):
    first = create(p, A, ONE)
    second = create(p, B, TWO, True)
    assert first['id'] != second['id']
    note(p, A).click()
    expect(p.locator('#notes-text')).to_have_value(ONE)
    p.fill('#notes-title', C)
    p.click('.doc-menu summary')
    p.click('#notes-menu-save')
    renamed = saved(p, C, ONE)
    assert not get(p, A)
    assert renamed['id'] == first['id'] and renamed['rev'] > first['rev']
    assert renamed['created'] == first['created'] and renamed['updated'] >= first['updated']
    note(p, B).click()
    expect(p.locator('#notes-text')).to_have_value(TWO)
    for suffix in ('x', 'y', 'z'):
        p.fill('#notes-text', TWO + suffix)
    p.click('[data-id="notes"] .close')
    expect(p.locator('#notes-text')).to_have_count(0)
    assert saved(p, B, TWO+'z')['id'] == second['id']
    print('WEB-03 · nomes próximos, UTF-8, botão, teclado, menu, renomeação e fechamento rápido OK')


def second_session(p, directory):
    assert get(p, C)['body'] == ONE and get(p, B)['body'] == TWO+'z'
    note(p, C).click()
    expect(p.locator('#notes-text')).to_have_value(ONE)
    p.once('dialog', lambda dialog: dialog.dismiss())
    p.click('#notes-delete')
    assert get(p, C)['body'] == ONE
    p.once('dialog', lambda dialog: dialog.accept())
    p.click('#notes-delete')
    expect(note(p, C)).to_have_count(0)
    assert not get(p, C)
    note(p, B).click()
    expect(p.locator('#notes-text')).to_have_value(TWO+'z')
    with p.expect_download() as info:
        p.click('#notes-export')
    path = Path(directory) / 'saida.txt'
    info.value.save_as(path)
    assert path.read_bytes() == (TWO+'z').encode()
    p.fill('#notes-text', TWO)
    saved(p, B, TWO)
    print('WEB-03 · segundo processo, cancelamento, exclusão confirmada, exportação e salvamento automático OK')


def concurrent(p):
    other = opened(p.context.new_page())
    for page in (p, other):
        note(page, B).click()
        expect(page.locator('#notes-text')).to_have_value(TWO)
        page.uncheck('#notes-auto')
    p.fill('#notes-text', 'Primeira aba')
    other.fill('#notes-text', 'Segunda aba')
    p.click('#notes-save')
    saved(p, B, 'Primeira aba')
    other.click('#notes-save')
    expect(other.locator('#notes-copy')).to_be_visible()
    expect(other.locator('#notes-text')).to_have_value('Segunda aba')
    other.click('#notes-copy')
    saved(other, B[:-4]+' 2.txt', 'Segunda aba')
    assert get(other, B)['body'] == 'Primeira aba'
    other.close()
    print('WEB-04 · divergência em duas abas e preservação de ambas as revisões OK')


def fail_write(p):
    p.uncheck('#notes-auto')
    previous = get(p, B)
    # Falha no segundo store deve cancelar também alterações do primeiro.
    p.evaluate("""() => {
      window.originalPut = IDBObjectStore.prototype.put;
      IDBObjectStore.prototype.put = function(...args){
        if (this.name==='contents') throw new DOMException('Cota', 'QuotaExceededError');
        return originalPut.apply(this,args);
      };
    }""")
    p.fill('#notes-title', C)
    p.fill('#notes-text', 'texto recuperável')
    p.click('#notes-save')
    expect(p.locator('#notes-status')).to_contain_text('Espaço insuficiente')
    assert get(p, B) == previous and not get(p, C)
    p.click('[data-id="notes"] .close')
    expect(p.locator('#notes-text')).to_have_value('texto recuperável')
    p.evaluate('() => {IDBObjectStore.prototype.put=originalPut;}')
    p.click('#notes-save')
    saved(p, C, 'texto recuperável')
    print('WEB-04 · cota insuficiente, transação desfeita, texto recuperável e nova tentativa OK')


def images(p):
    p.evaluate("""async () => {
      const canvas = document.createElement('canvas');
      const real = await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
      await ZyFS.saveImage(real);
      const check = blob=>new Response(blob).arrayBuffer().then(v=>Array.from(new Uint8Array(v)).join(','));
      for(const bad of [new Blob([]),new Blob(['{"a":'],{type:'application/json'}),
            new Blob(['falsa'],{type:'image/png'}),new Blob([real],{type:'image/jpeg'}),
            real.slice(0,12,'image/png'),new Blob([new Uint8Array(4194305)],{type:'image/png'})]) {
        let denied=false;
        try {await ZyFS.saveImage(bad);} catch {denied=true;}
        if(!denied || (await check(await ZyFS.loadImage()))!==(await check(real))) throw Error('Imagem anterior alterada');
      }
    }""")
    print('WEB-06 · PNG, vazio, JSON incompleto, tipo falso, MIME incompatível, truncado e limite de tamanho OK')


def main():
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        profile_dir = str(Path(tmp) / 'perfil')
        with profile(pw.chromium, profile_dir) as page:
            first_session(page)
        with profile(pw.chromium, profile_dir) as page:
            second_session(page, tmp)
            concurrent(page)
            fail_write(page)
            images(page)
        with profile(pw.chromium, profile_dir, True) as page:
            create(page, A, ONE)
            expect(page.locator('#notes-status')).to_contain_text('Temporário')
            expect(page.locator('#notes-text')).to_have_value(ONE)
        with profile(pw.chromium, profile_dir) as page:
            assert not get(page, A)
            assert get(page, C)['body'] == 'texto recuperável'
        assert not ERRORS, ERRORS
        print('WEB-04 · IndexedDB bloqueado, sessão temporária isolada e reabertura do volume original OK')


if __name__ == '__main__':
    main()
