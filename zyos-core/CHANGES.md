# ZyOS Core 0.4.2 · CEZBYTE

Diagnóstico por serial e exceções, validação de memória, diretórios e revisões
no ZyFS, edição de texto com acentos, exportação e novas verificações de boot.
O painel Segurança informa condições da sessão. Os relatórios seguintes são históricos.

# ZyOS Core 0.4.1 · alterações

- O novo painel de partida acende os segmentos dos anéis após plataforma,
  armazenamento e ambiente. Mostra o firmware em uso e distingue ZyFS de sessão
  em memória. A marca e as curvas são preparadas na compilação.
- A página Papel de parede separa as faixas que seguem o tema da imagem
  importada. A fonte do fundo é salva no bit 5 das preferências existentes.
  A restauração de uma paleta preserva essa escolha.
- O importador copia um volume ZyFS para um novo arquivo e usa a região livre a
  partir do setor 257. O núcleo lê o cabeçalho e verifica as dimensões e o CRC32.
  As gravações normais continuam limitadas aos setores 1 a 256.
- A foto utiliza 546.816 bytes de memória estática (534 KiB). O painel reutiliza
  a superfície de desenho do desktop. O disco permanece em 1 MiB e a ISO em
  390 KiB. A amostra Horizonte é fornecida no disco do kit, fora da ISO.
- Arquivos novos no Core incluem `assets/boot-wordmark.svg`, `kernel/startup.c`,
  `tools/boot_art.py`, `tools/wallpaper.py` e `examples/horizonte.svg`.
  O build, as configurações, o desenho da área de trabalho, a leitura do
  disco, o kit e as verificações foram atualizados. Nenhum módulo foi removido
  nesta versão.

## Histórico

# ZyOS Core 0.4 · inventário da atualização

A comparação usa os arquivos locais da 0.3.1 imediatamente antes desta rodada,
incluindo os que ainda não estavam versionados pelo Git. As listas abaixo usam
caminhos relativos à raiz do repositório e comparação byte a byte por SHA-256.
Saídas de build, o índice do Git e caches de Python ficam fora da contagem.
Dos 87 arquivos iniciais, 61 ficaram idênticos, 22 foram alterados e
4 foram removidos. Foram adicionados 13, incluindo este inventário.

## Escopo das remoções

- **Library / Livraria.** Janela, cartões, acesso rápido aos exemplos, atalhos
  e entradas de pesquisa. O guia e os arquivos de exemplo continuam no Explorador.
- **Academia.** Janela, catálogo, abertura e geração dos exercícios da Academia,
  atalhos e controles. Nenhum arquivo particular foi procurado ou apagado.
- **Estudos.** Módulo das seis lições, pesquisa de perguntas, respostas,
  indicadores de acerto, acesso via F6 e comando `estudos`. Os doze bits de
  progresso deixaram de ser usados. A busca sem acentos continua no Iniciar.
- As três áreas foram retiradas também do HTML legado, seus estilos, rotinas,
  atalhos e do gerador de ícones. Não havia pacotes ou serviços instalados
  desses módulos na base independente. Registros históricos não são componentes
  de execução e foram preservados. Os testes específicos foram substituídos
  por testes dos novos recursos, mantendo a cobertura das demais funções.
- Na pasta de build local foram retirados o objeto `study.o` e seis capturas
  antigas dos três aplicativos em BIOS e UEFI. As versões publicadas antes
  desta entrega ficam intactas.
- A pedido do dono, a marca da empresa não é exibida em Configurações nem no
  rodapé do menu. A identificação permanece por escrito. O botão Iniciar usa
  duas órbitas e um núcleo, desenhados para o Core. A imagem provisória
  produzida durante esta rodada não faz parte do produto.

## Funcionamento e peso

- Os desenhos vetoriais de aplicativos são convertidos na compilação para 26
  e 38 pixels, com filtragem e paleta RGBA compartilhada. A máscara do átomo
  usa 36 amostras por pixel na geração. O sistema carrega somente os dados
  compactos e colore o átomo conforme o tema.
- A área de trabalho calcula gradientes em faixas de 24 linhas para reduzir o
  número de páginas acessadas a cada passo. Ao digitar em editores, Terminal
  ou Navegador, uma janela opaca pode ser atualizada sem recompor o fundo.
  Atualizações assíncronas invalidam esse atalho. O cursor e o relógio continuam
  com cópias parciais. Não há laço contínuo de animação.
- No modo automático, a ausência de aceleração implica transparência simples.
  O desfoque manual usa uma grade de 129 × 97 cores, 50.052 bytes, sem segundo
  framebuffer para o efeito. A janela volta ao modo simples durante o arraste.
- O núcleo usa otimização por tamanho e a interface prioriza velocidade.
  O espaço FAT de boot foi ajustado de 192 para 160 KiB para acomodar o
  aumento do código BIOS sem ampliar o arquivo ISO. O limite da imagem de
  boot deve ser revisto se o executável EFI crescer.
- As ferramentas externas de catálogo e jogos ficam fora da ISO. Consulte
  [GAMES.md](GAMES.md) e [TESTES.md](TESTES.md) para limites e medições.

## Removidos (4)

- `out/icons/ZyOS/scalable/apps/zyos-academy.svg`
- `out/icons/ZyOS/scalable/apps/zyos-library.svg`
- `out/icons/ZyOS/scalable/apps/zyos-study.svg`
- `zyos-core/kernel/study.c`

## Alterados (22)

- `ARCHITECTURE.md`
- `README.md`
- `ZyOS.html`
- `scripts/make-icons.py`
- `zyos-core/Makefile`
- `zyos-core/README.md`
- `zyos-core/TESTES.md`
- `zyos-core/WINDOWS.md`
- `zyos-core/kernel/apps.c`
- `zyos-core/kernel/core.h`
- `zyos-core/kernel/main.c`
- `zyos-core/kernel/net.c`
- `zyos-core/kernel/storage.c`
- `zyos-core/kernel/ui.c`
- `zyos-core/kernel/web.c`
- `zyos-core/kernel/zy.c`
- `zyos-core/tools/disk.py`
- `zyos-core/tools/kit.py`
- `zyos-core/tools/test.py`
- `zyos-core/tools/unit.c`
- `zyos-core/tools/unit.sh`
- `zyos-core/tools/verify.py`

## Novos (13)

- `zyos-core/CHANGES.md`
- `zyos-core/GAMES.md`
- `zyos-core/assets/icons.svg`
- `zyos-core/assets/themes.json`
- `zyos-core/benchmarks/redraw.py`
- `zyos-core/kernel/security.c`
- `zyos-core/kernel/theme.c`
- `zyos-core/optional/test-play.sh`
- `zyos-core/optional/zyos-play`
- `zyos-core/tools/atom.py`
- `zyos-core/tools/icons.py`
- `zyos-core/tools/sources.py`
- `zyos-core/tools/style.py`

## Preservados sem alteração (61)

- `.gitignore`
- `BUILD.md`
- `CHANGELOG.md`
- `CONTRIBUTING.md`
- `HARDWARE.md`
- `LICENSES.md`
- `ROADMAP.md`
- `SECURITY.md`
- `archiso/airootfs/usr/bin/zyos-verify`
- `archiso/airootfs/usr/lib/zyos/verify_iso.py`
- `archiso/airootfs/usr/share/applications/zyos-verify.desktop`
- `archiso/airootfs/usr/share/icons/hicolor/scalable/apps/zyos-verify.svg`
- `assets/logo.svg`
- `assets/syslinux-splash.svg`
- `assets/wallpaper.svg`
- `docs/PROTOTYPE-README.md`
- `docs/historico/3646b2b/ZyOS-0.1-Alpha-x86_64.build-report.txt`
- `docs/historico/3646b2b/ZyOS-0.1-Alpha-x86_64.iso.sha256`
- `docs/historico/DEVELOPMENT_STATUS.md`
- `docs/historico/README.md`
- `out/icons/ZyOS/scalable/apps/zyos-apps.svg`
- `out/icons/ZyOS/scalable/apps/zyos-central.svg`
- `out/icons/ZyOS/scalable/apps/zyos-control.svg`
- `out/icons/ZyOS/scalable/apps/zyos-devcenter.svg`
- `out/icons/ZyOS/scalable/apps/zyos-drivers.svg`
- `out/icons/ZyOS/scalable/apps/zyos-files.svg`
- `out/icons/ZyOS/scalable/apps/zyos-monitor.svg`
- `out/icons/ZyOS/scalable/apps/zyos-network.svg`
- `out/icons/ZyOS/scalable/apps/zyos-notes.svg`
- `out/icons/ZyOS/scalable/apps/zyos-seclab.svg`
- `out/icons/ZyOS/scalable/apps/zyos-terminal.svg`
- `out/icons/ZyOS/scalable/apps/zyos-toolkit.svg`
- `out/icons/ZyOS/scalable/apps/zyos-windows-apps.svg`
- `out/icons/ZyOS/scalable/mimetypes/text-x-generic.svg`
- `out/icons/ZyOS/scalable/places/folder.svg`
- `out/icons/ZyOS/scalable/places/user-desktop.svg`
- `out/icons/ZyOS/scalable/places/user-home.svg`
- `out/icons/ZyOS/scalable/places/user-trash-full.svg`
- `out/icons/ZyOS/scalable/places/user-trash.svg`
- `out/preflight.txt`
- `scripts/blackarch-keyring.sh`
- `scripts/build-iso.sh`
- `scripts/check-sources.sh`
- `scripts/lint.sh`
- `scripts/setup-build-env.sh`
- `scripts/test-qemu.sh`
- `scripts/validate.sh`
- `tests/smoke.sh`
- `tests/test_verify_gtk.py`
- `tests/test_verify_iso.py`
- `zyos-core/.gitignore`
- `zyos-core/boot/cd.asm`
- `zyos-core/boot/efi.c`
- `zyos-core/boot/entry.asm`
- `zyos-core/boot/kernel.ld`
- `zyos-core/examples/ola.asm`
- `zyos-core/kernel/pe.c`
- `zyos-core/kernel/platform.c`
- `zyos-core/kernel/runtime.c`
- `zyos-core/tools/fonts.py`
- `zyos-core/tools/measure.py`
