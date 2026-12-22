#!/usr/bin/env python3
"""Exercita os aplicativos Web e os complementos sem rede, em perfil descartável."""
import argparse
import io
import os
import re
import wave
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def launch(page, app):
    page.click('#start')
    page.click(f'#grid [data-app="{app}"]')
    window = page.locator(f'.window[data-id="{app}"]')
    expect(window.locator('.ax-app')).to_be_visible()
    return window


def click(window, name):
    window.get_by_role('button', name=name, exact=True).click()


def terminal(page):
    win = launch(page, 'term')
    field = win.locator('#termin')
    output = win.locator('#termout')

    def command(text, fragment=None):
        field.fill(text)
        field.press('Enter')
        page.wait_for_function('!document.querySelector("#termin").readOnly')
        if fragment is not None:
            assert fragment in output.text_content(), (text, output.text_content())

    command('help', 'mkdir')
    command('mkdir "Café da manhã"', '/Café da manhã')
    command('cd "Café da manhã"')
    command('pwd', '/Café da manhã')
    command('touch "Guia local.txt"')
    page.evaluate(r'ZyFS.write("/Café da manhã/Guia local.txt","Olá, mundo!\nAção")')
    command('touch "Guia local.txt"')
    command('cat "Guia local.txt"', 'Olá, mundo!\nAção')
    command('ls -l', 'Guia local.txt')
    command('theme oceano', 'Tema oceano')
    command('sysinfo', 'Concorrência')
    command('echo <teste>', '<teste>')
    assert not output.locator('teste').count()
    click(win, 'Aba 2')
    expect(output).not_to_contain_text('Guia local')
    click(win, 'Aba 1')
    field.press('ArrowUp')
    expect(field).to_have_value('echo <teste>')
    field.fill('vers')
    field.press('Tab')
    expect(field).to_have_value('version ')
    command('clear')
    expect(output).to_be_empty()
    command('version', 'ZyOS Web')
    command('date')
    assert re.search(r'\d{2}:\d{2}:\d{2}', output.text_content())
    win.locator('.close').click()


def navigation(page):
    win = launch(page, 'web')
    address = win.locator('#web-address')
    frame = win.locator('#web-content')
    click(win, 'Abrir index.html')
    expect(frame).to_contain_text('Minha página')
    click(win, 'Favoritar')
    click(win, 'Jogar')
    click(win, '5')
    expect(frame).to_contain_text('Circuito resolvido!')
    click(win, 'Próxima fase')
    expect(frame).to_contain_text('Fase 2')
    click(win, 'Voltar')
    expect(frame).to_contain_text('Minha página')
    click(win, 'Avançar')
    expect(frame).to_contain_text('Circuito')
    html = '<h1>Leitura &amp; texto</h1><img src="https://invalid.example"><script>console.error("execução inesperada")</script>'
    page.evaluate("text => ZyFS.write('/leitura.html',text)", html)
    address.fill('/leitura.html')
    address.press('Enter')
    expect(frame).to_contain_text('Leitura & texto')
    expect(frame.locator('img,script')).to_have_count(0)
    address.fill('https://invalid.example')
    address.press('Enter')
    expect(frame.locator('a')).to_have_attribute('rel', 'noopener noreferrer')
    win.locator('.close').click()
    win = launch(page, 'web')
    win.get_by_label('Favoritos').select_option('/index.html')
    expect(frame).to_contain_text('Minha página')
    win.locator('.close').click()


def toolkit(page):
    win = launch(page, 'tools')
    log = win.locator('#tools-log')
    expect(log).to_contain_text('pixel conferida')
    click(win, 'Teclado')
    page.keyboard.press('k')
    expect(log).to_contain_text('KeyK')
    click(win, 'Armazenamento')
    expect(log).to_contain_text('arquivos')
    click(win, 'Registros')
    expect(log).to_contain_text('evento recebido')
    click(win, 'Inspeção')
    expect(win.locator('.ax-hex')).to_contain_text('HEX')
    click(win, 'Calculadora')
    win.get_by_label('Primeiro número').fill('1,2')
    win.get_by_label('Segundo número').fill('0,8')
    click(win, 'Calcular')
    expect(win.locator('output')).to_have_text('2')
    click(win, 'Calendário')
    today = win.locator('.ax-month [aria-current="date"]')
    expect(today).to_have_count(1)
    expect(win.locator('.ax-end')).to_have_text(re.compile(r'\d{2}:\d{2}:\d{2}'))
    click(win, 'Próximo mês')
    expect(today).to_have_count(0)
    click(win, 'Hoje')
    expect(today).to_have_count(1)

    # Duas amostras efêmeras. As rejeições posteriores devem manter a seleção.
    click(win, 'Mídia')
    audio = io.BytesIO()
    with wave.open(audio, 'wb') as file:
        file.setparams((1, 2, 8000, 0, 'NONE', 'sem compressão'))
        file.writeframes(b'\x00\x00' * 800)
    uploader = win.locator('input[type=file]')
    uploader.set_input_files([
        {'name': 'janela.png', 'mimeType': 'image/png', 'buffer': win.screenshot()},
        {'name': 'silencio.wav', 'mimeType': 'audio/wav', 'buffer': audio.getvalue()}
    ])
    expect(win.locator('.ax-media img')).to_be_visible()
    click(win, 'silencio.wav')
    expect(win.locator('.ax-media audio')).to_be_visible()
    for data in [b'', b'formato incorreto', b'\x89PNG\r\n\x1a\n']:
        uploader.set_input_files({'name': 'teste.png', 'mimeType': 'image/png', 'buffer': data})
        expect(win.locator('.ax-screen p[role=status]')).to_contain_text('2 mantidos')
        expect(win.locator('.ax-media audio')).to_be_visible()
        expect(uploader).to_be_enabled()
    win.locator('.close').click()


def system(page):
    security = launch(page, 'security')
    expect(security.locator('#security-status')).to_contain_text('leitura confirmada')
    monitor = launch(page, 'system')
    click(monitor, 'Janelas')
    click(monitor, 'Fechar Segurança')
    expect(security).to_have_count(0)
    click(monitor, 'Monitor')
    expect(monitor.locator('#system-metrics dd').last).to_have_text('1')
    monitor.locator('.close').click()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', choices=['chromium', 'firefox', 'webkit'], default='chromium')
    args = parser.parse_args()
    errors = []
    with sync_playwright() as pw:
        executable = os.environ.get(args.browser.upper() + '_EXECUTABLE')
        browser = getattr(pw, args.browser).launch(executable_path=executable)
        print(args.browser, browser.version, '· file:// · offline', flush=True)
        context = browser.new_context(offline=True, viewport={'width': 1024, 'height': 768}, reduced_motion='reduce')
        page = context.new_page()
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        page.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        page.set_default_timeout(6000)
        page.goto((ROOT / 'ZyOS.html').as_uri())
        expect(page.locator('#boot')).to_be_hidden()
        page.evaluate('ZyFS.ready')
        for case in (terminal, navigation, toolkit, system):
            case(page)
            assert not errors, errors
            print(case.__name__, 'APROVADO', flush=True)
        browser.close()


if __name__ == '__main__':
    main()
