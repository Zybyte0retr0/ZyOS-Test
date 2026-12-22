# ZyOS Web · validação no navegador

As execuções usam o HTML gerado do repositório, perfis descartáveis e textos sintéticos. O teste não acessa o perfil normal do usuário. A saída do servidor HTTP local se limita ao arquivo de teste sob o caminho `/ZyOS-Test/`. O modo `file://` não precisa desse servidor.

## Como repetir

No diretório do projeto, em um ambiente Python isolado com os requisitos do navegador instalados, execute os comandos abaixo.

```sh
python3 -m pip install playwright==1.56.0
python3 -m playwright install chromium
python3 web/build.py
python3 web/build.py --check
python3 tests/web-integration.py --browser chromium --output dist/web-tests
```

A opção `CHROMIUM_EXECUTABLE` permite apontar para o executável de testes disponibilizado no ambiente. A suíte pode usar outro motor gerenciado pelo Playwright com `--browser firefox` ou `--browser webkit` se o binário compatível estiver instalado. A prova complementar abaixo utiliza o próprio Firefox ESR via WebDriver BiDi. Ela é independente do Firefox modificado do Playwright.

```sh
python3 -m pip install websockets==16.0
python3 tests/web-firefox.py --firefox /usr/bin/firefox-esr --output dist/web-tests
```

Consulte `dist/web-tests/chromium/resultado.json` e `dist/web-tests/firefox-bidi/resultado.json`. Cada relatório contém a versão do navegador, o SHA-256 do HTML, a lista de capturas e os erros. A suíte principal termina com erro na primeira asserção que falhar. Os fluxos posteriores precisam de nova execução.

## Escopo

- O primeiro processo Chromium abre o arquivo local com a rede desativada. Os testes acionam menus, atalhos, notas, arquivos, editor e terminal. O simulador é desligado e o processo do navegador encerrado.
- O segundo processo reabre o mesmo HTML no mesmo perfil. O teste lê o caminho final no IndexedDB e confere o texto completo pela interface de Notas. Depois uma recarga com IndexedDB bloqueado testa o estado temporário.
- O terceiro processo abre a saída estática por HTTP em um subdiretório de uma origem separada. O teste confirma que os dados da origem anterior permanecem isolados.
- As 500 alternâncias de foco usam a rotina pública `Z.open`. Arraste, redimensionamento, encaixe, maximização, minimização, restauração, pesquisa e navegação usam eventos de teclado e ponteiro. A instrumentação do monitor contabiliza timers criados e liberados nas aberturas consecutivas.
- A verificação de remoção combina inspeção do HTML, registro, pesquisa, comandos e reinício com chaves antigas sintéticas. O teste não reativa o importador antigo. A chave de dados legada permanece inalterada.
- O Firefox ESR repete a abertura local, captura os três tamanhos de tela, muda o tema, escreve uma nota, recarrega e confere o texto e o destaque da interface. Essa recarga é distinta da reabertura entre processos em Chromium.

## Referências

Foram abertas e inspecionadas em folhas de contato as 34 imagens de [0.4](galeria/0.4/) e as 16 de [0.4.1](galeria/0.4.1/), na ordem dos nomes publicados. Os 50 PNGs são distintos, medem 1024 × 768 e aparecem em seus respectivos índices. A referência do boot é a sequência de anéis da 0.4.1, do desktop são as capturas 07 e 08, do menu são 13 e 14 e de Arquivos é a captura 07 da 0.4. As outras resoluções avaliam a adaptação, pois não há amostra nativa nesses tamanhos. A conferência visual não estabelece um percentual de semelhança.
