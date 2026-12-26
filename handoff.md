# Handoff

## Contexto e objetivo atual
- A Alpha 5 foi integrada à `main` em `ad90d15`. A tag publicada aponta para `42fa648`. O histórico abaixo descreve as etapas anteriores.
- A branch `engenharia/linux-confiabilidade` parte dessa base e incorpora os registros até `aa9a344`. Sem nova versão, alterações no Black Glass ou mudanças na linha Core.
- Referências de manutenção em `docs/BUILD.md`, `docs/KNOWN-ISSUES.md`, `docs/TEST-REPORT.md` e `docs/DEVELOPER-GUIDE.md`.

## Manutenção de 26/12/2026

`42dd7cc` corrige os marcadores do instalador em pt_BR. `4897342` acrescenta o diagnóstico do pacote GRUB e interrompe a atualização se faltar um índice. `9ecf4c5` valida o Plymouth antes da sessão e torna os erros de QML detectados uma falha explícita. As duas suítes passaram. Consulte [o relatório](docs/TEST-REPORT.md#revisão-de-manutenção-de-26122026) para distinguir a ISO de teste da Alpha 5 publicada. A próxima validação é conferir visualmente as novas capturas e o resumo do instalador na VM.

## Concluído e validado
- [x] Base conferida: `next/linux` não avançou além da referência, e a Alpha 1 está publicada como pré-release — nenhum arquivo alterado
- [x] Leitura do overlay, build, testes e fluxo de publicação — nenhum arquivo alterado
- [x] Tokens, gerador e saídas do tema (`make theme`, `make theme-check`) — `desktop/theme/`, `desktop/overlay/usr/share/{color-schemes,konsole,plasma,zyos,wallpapers}`
- [x] Painel flutuante, favoritos e tema global `org.cezbyte.desktop`, vistos em sessão Plasma 6.3.4 (Ubuntu 25.04, 1280×800) — `desktop/overlay/usr/share/plasma/look-and-feel/`, `linux/configure`
- [x] Perfil leve automático, rodado na mesma sessão; repetir não altera o estado — `desktop/overlay/usr/local/bin/zyos-visual`
- [x] Central e Developer Center com os tokens; testes de contraste, divergência e perfil visual — `zyos-desktop`, `center.py`, `desktop/test.py`
- [x] Corrigida a fonte da Alpha 1: o formato curto virava peso 900 no Qt 6 — `desktop/overlay/etc/skel/.config/kdeglobals`
- [x] Vistos em sessão: Dolphin e Konsole encaixados, seleção, menu com "Instalar ZyOS", Sobre com o crédito e persistência de Noite após reabrir — nenhum arquivo alterado
- [x] ISO de `cad0275` gerada e aprovada nos quatro cenários (execução 51134177561, 29 a 33 s até `ZYOS_PASS`); capturas inspecionadas
- [x] Instalador: lista de remoção só com pacotes instalados e simulação no build; `resume=`/`nomodeset` preservados; os-prober ligado — `linux/configure`. Trechos executados em chroot, sem instalação real em disco
- [x] Sessão Live não bloqueia a tela: controle bloqueia, com a correção nem `Lock` por D-Bus nem Meta+L bloqueiam — `9998-zyos`
- [x] `zyos update` com kernel novo, versão lida de `os-release`, exportação, ícones das janelas, `visual.json` corrompido, contraste de erro — `backend.py`, `center.py`, `zyos-desktop`, `zyos-visual`, `desktop/theme/`
- [x] Logo oficial recebida e integrada, vista no menu, na Central e no Sobre — `assets/`, `desktop/activate.sh`, `desktop/overlay/usr/share/icons/hicolor/`
- [x] ISO de `b74a103` aprovada nos quatro cenários com `ZYOS_THEME_OK` (execução 51143699122, 33 a 36 s até `ZYOS_PASS`, `publish` pulado). Boot com a logo e área de trabalho inspecionados. SHA-256 `0825ccb10101ac0ce91d36872127e721cb9e1343c88707e76c20e2a1711f92c0`
- [x] Pastas do usuário criadas antes da sessão e ícone do instalador posto por `9998-zyos`; o script da Debian falha com o espaço de "Área de trabalho" (reproduzido em chroot)
- [x] `VERSION` em `1.0.0-alpha.2`, com notas, README, CHANGELOG e relatório atualizados
- [x] ISO `1.0.0-alpha.2` de `7a56dff` aprovada nos quatro cenários (execução 51326826553, 33 a 37 s), capturas inspecionadas. SHA-256 `c292867bca58e4b435ebd21945d7b89666c3c54741966dc2657170cfc941e4bc`
- [x] **`v1.0.0-alpha.2` publicada como pré-release** pela execução 51329262067. Tag em `162f9d9`, 22 anexos, hashes conferidos, quatro cenários em 33 a 38 s. ISO de 1.927.428.096 bytes, SHA-256 `3a2fe10b63ceabb4e0876ecd95626f0485703a8378ae57676f001ae80872534e`. Nunca mover a tag

- [x] Instalador volta a abrir, aceita senhas e usa São Paulo — `linux/calamares/`, commit `995dcd7`, também em `claude/nifty-volta-0xuzb6`
- [x] Black Glass, fases 0 a 7, vistas em sessão Plasma 6.3.4 de laboratório: menu iniciar, central, personalização, ícones, papéis de parede, bloqueio, encerramento, login e instalador escuro — `desktop/`, `linux/calamares/`, `docs/design/`

- [x] ISO Black Glass de `071eef4` aprovada nos quatro cenários (execução 51359467203, 32 a 38 s, `publish` pulado). Capturas da CI não inspecionadas: host `productionresultssa30` bloqueado
- [x] Instalação completa em discos virtuais BIOS e UEFI, com reinício, login e persistência — `docs/TEST-REPORT.md`
- [x] Black Glass visto no sistema instalado, com desfoque. Relatório e matriz — `docs/design/REPORT.md`

- [x] ISO de `0542b2e` instalada sem alterações em BIOS e UEFI, pela tela, com boot pelo disco e login — `docs/TEST-REPORT.md`

## Histórico de entregas e pendências
- [x] **Alpha 3 publicada** em https://github.com/Zybyte0retr0/ZyOS-Test/releases/tag/v1.0.0-alpha.3, commit `00e1050`. Pull request para a `main`: https://github.com/Zybyte0retr0/ZyOS-Test/pull/2, aberta a partir de `next/linux`.
- [x] Pull request 2 integrada à `main` em 24/12/2026, por pedido do proprietário, commit `ad90d15`. A página inicial mostra o README do ZyOS Linux.
- [x] Capturas intermitentes em BIOS. A Alpha 5 publicada tem quatro PNGs iniciais válidos. A espera fixa deu lugar à verificação do quadro em `tests/next/splash.py`.
- [ ] Avisos nas notas das Alphas 1 e 2 não aplicados: a API recusa com 403. O texto é entregue ao proprietário.

- [x] **Alpha 5 publicada** em https://github.com/Zybyte0retr0/ZyOS-Test/releases/tag/v1.0.0-alpha.5, commit `42fa648`, execução 51560694216, 22 anexos. ISO de 1.945.499.648 bytes, SHA-256 `bf5af211dc25ccf01fc58947151c5973a1bc69749591093ffb45d4f44f434e4b`. Nunca mover a tag.
- [x] **Alpha 5, assinatura CEZBYTE com a logo**: `Signature.qml` no rodapé do menu e nome em `linux/calamares/show.qml`. O proprietário decidiu em 24/12/2026 não usar assinatura digital com chave secreta; o código dela foi removido e está no histórico, commit `a9453a2`. Não pedir chave de novo sem que o proprietário queira. Candidata `8dc7a02`, execução 51558337187, quatro cenários em 33 a 36 s, capturas inspecionadas, ISO de 1.945.495.552 bytes, SHA-256 `a8673689a7a94a293849d01dbb3214f71ebec389d05357052e753df387327f76`. README, notas e galeria atualizados. Publicação autorizada pelo proprietário em 24/12/2026 e enviada por `next/linux`.
- [x] **Alpha 4 publicada** em https://github.com/Zybyte0retr0/ZyOS-Test/releases/tag/v1.0.0-alpha.4, commit `7243e68`, execução 51482752226. ISO de 1.945.425.920 bytes, SHA-256 `eebd30ffe1e1f2a8e5fa7f8890d39d8e96f90de909b3fe8ec3c4a22186cd0887`. Nunca mover a tag.
- [x] **Alpha 4, vidro nas janelas**: estilo `desktop/glass/`, perfis em `zyos-visual`, lâmina `Glass.qml`. README, notas e relatório atualizados. Candidata `d807b15`, execução 51456013515, quatro cenários em 32 a 34 s, capturas inspecionadas, ISO de 1.945.503.744 bytes, SHA-256 `2b5dde840a8c22362f4186bfd4fdeeffd733c92dadc427922207918416e63787`. Publicação autorizada pelo proprietário em 24/12/2026 (UTC) e enviada por `next/linux`; conferir a Release `v1.0.0-alpha.4`. A pull request 2 usa essa branch e passa a incluir a Alpha 4.

## Próximos passos
1. Conferir o resumo do Calamares com escolhas diferentes de fuso e teclado, em disco virtual vazio.
2. Validar uma atualização completa no sistema instalado e estudar a manutenção do GRUB por firmware sem presumir o disco de destino.
3. Medir desfoque, quadros e latência em máquina física com aceleração (`docs/design/PERFORMANCE.md`).
4. Separar validação e promoção do artefato em `linux.yml`, para revisar as capturas antes de publicar.

## Erros encontrados na auditoria
Seção escrita pelo subagente de auditoria. Cada item traz arquivo, linha e evidência. Confirmar antes de corrigir.
- [x] **Gravidade baixa** · `boot/grub.cfg:17` · Textos do menu do GRUB sem acento e diferentes da documentação. Como acontece: as linhas 17, 20, 23 e 26 mostram "Graficos seguros", "Diagnostico em console", "Mostrar log de inicializacao" e "Persistencia configurada". README.md:53 e docs/INSTALLATION.md:6 chamam a opção de "Gráficos seguros". Evidência: `menuentry 'ZyOS  |  Graficos seguros' {`. Certeza: confirmado. **Decisão: manter. O menu usa o console de texto sem fonte carregada, que não desenha acentos.**
- [x] **Gravidade baixa** · `apps/overlay/usr/lib/zyos-dev/center.py:184` · A saída do processo é decodificada bloco a bloco. Como acontece: `readAllStandardOutput()` entrega pedaços de bytes; um caractere UTF-8 de dois bytes cortado entre blocos vira dois "�" no log. Afeta saídas longas (`zyos hardware`, `doctor`, `drivers`) e a primeira linha de `zyos info`, que traz "·". Evidência: "ZyOS 1.0.0-alpha.3 · CEZBYTE" decodificado em dois blocos dá "ZyOS 1.0.0-alpha.3 �� CEZBYTE". Certeza: provável, depende de como o Qt divide a leitura. **Corrigido com decodificador incremental.**
- [x] **Gravidade baixa** · `desktop/overlay/usr/local/bin/zyos-desktop:322` · A janela Personalização diz "Nada foi alterado" mesmo quando a gravação já ocorreu. Como acontece: `motion` (linhas 320-323) e `buttons` (linhas 402-405) gravam em kdeglobals/kwinrc e só depois chamam `reconfigure()`. Se o KWin não responder, o retorno é falso e `apply()` (linhas 391-393) avisa que nada mudou, embora o arquivo tenha sido alterado. Evidência: `lambda on: write_config(...) and self.reconfigure()`. Certeza: confirmado; o gatilho é raro. **Corrigido: a mensagem não afirma mais que nada mudou.**
- [x] **Gravidade baixa** · `desktop/overlay/usr/local/bin/zyos-desktop:281` · `visual_mode()` falha com modo que não é texto. Como acontece: um `visual.json` com `"mode": []` faz `dict.get` receber um valor não hashable. O `TypeError` escapa do `try` (linhas 276-280) e a Personalização não abre. O `zyos-visual` tolera o mesmo arquivo porque checa o tipo antes. Evidência: `return {"leve": "performance", "vidro": "balanceado"}.get(mode, mode)`. Certeza: confirmado; só com arquivo editado à mão. **Corrigido: valor que não é texto volta ao automático.**
- [x] **Gravidade baixa** · `apps/overlay/usr/lib/zyos-dev/backend.py:72` · `zyos dev status` não mostra o estado dos perfis. Como acontece: `report('dev')` roda só o grupo 'dev' (NetworkManager) e as versões de TOOLS. A lista de perfis instalados nunca é impressa, mas DEVELOPER-GUIDE.md:33 lista o comando em "Perfis e diagnóstico". Evidência: `'dev': ['systemctl is-active NetworkManager'],`. Certeza: confirmado. **Decisão: manter. `zyos dev list` lista os perfis e `status` mostra as ferramentas instaladas.**
- [x] **Gravidade baixa** · `desktop/overlay/usr/share/plasma/look-and-feel/org.cezbyte.desktop/contents/layouts/org.kde.plasma.desktop-layout.js:22` · A documentação diz que Meta abre o lançador, mas o layout só define Alt+F1. Como acontece: docs/DESIGN.md:5 promete Meta; nenhum arquivo do repositório liga Meta a `org.cezbyte.launcher`. Se o Plasma 6.3 não usar Meta sem o Kickoff no painel, a tecla não abre nada. Evidência: `launcher.globalShortcut = "Alt+F1";`. Certeza: provável; não testado em Plasma. **Descartado: o Plasma liga Meta ao lançador do painel que tem Alt+F1.**
- [x] **Gravidade baixa** · `.github/workflows/linux.yml:7` · O filtro de `pull_request` não cobre arquivos que o build e a publicação leem. Como acontece: uma PR que muda só VERSION, Makefile, assets/, scripts/ ou docs/ não dispara a esteira Linux, mas esses arquivos entram na ISO ou na release (linux/build:16-17, linux/release:11 e 30; `make iso` em linux.yml:28). Evidência: `paths: ['linux/**','apps/**','boot/**','desktop/**','tests/next/**','.github/workflows/linux.yml']`. Certeza: confirmado. Pushes não têm filtro, então só afeta PRs. **Corrigido: o filtro cobre VERSION, Makefile, assets, scripts e as notas.**
- [x] **Gravidade baixa** · `scripts/join.ps1:23` · `[IO.File]::Move` falha se a ISO de destino já existir. Como acontece: o script copia todas as partes para um temporário (vários GB) e só então chama Move, que não substitui arquivo existente. Quem roda de novo depois de uma reconstrução descobre o erro só no fim. O `join.sh` evita isso, pois aborta logo na linha 5 se a imagem existir. Evidência: `[IO.File]::Move($tmp, $file)`. Certeza: confirmado pelo comportamento de File.Move no .NET. **Corrigido: o script para no início se a imagem já existir.**

## Decisões técnicas e restrições importantes
- **Pedido do proprietário:** manter o papel de parede Black Glass. Layout de Windows 11 com acabamento de macOS e vidro nas superfícies do sistema: menu, central, arquivos e bordas.
- `linux.yml` dispara por push em `main` e `next/linux`, por PR nos caminhos listados ou manualmente. As branches `claude/nifty-volta-0xuzb6` e `feature/black-glass-design` geram ISO, mas o job `publish` não roda nelas.
- **Não use `[preview]` sem autorização do proprietário.** Em `next/linux` ele publica assim que o job `live` passa, sem revisão visual.
- **Regra do proprietário (23/12/2026):** a cada versão nova, atualizar o repositório inteiro, inclusive o README, com capturas, melhorias e comparações com as versões anteriores. Informar o que o GitHub não deixar editar e entregar o texto pronto.
- Não mover tags, não usar force-push nem reset destrutivo, não alterar a política da `main`, não dar escrita ao job de teste.
- Preservar Noite, Dia, temas personalizados, boot ZyOS/CEZBYTE, gráficos seguros, Wayland/X11, sandbox do Chromium e o Core 0.4.3. Não incluir ZyStore.
- Não remover asserções dos testes nem simular o sistema. Manter `ZYOS_REQUIRE_KVM=1` e o `setfacl` por cenário na CI.

- O vidro líquido usa 0,78 e só é legível porque o KWin escurece o fundo (`smoke` nos tokens). `desktop/test.py` mede o contraste sobre branco, preto e amarelo. Não há refração: não declarar.
- Ícones: `/usr/local/lib/zyos/icons` liga os nomes derivados ao Breeze Dark no build. Sem isso, `folder-new` vira `folder`.
- "Central de controle" é o plasmoide. A antiga janela `zyos-desktop --control` agora se chama Ajustes do ZyOS.
- Favoritos: a lista fica só em `org.kde.plasma.desktop-layout.js`; o `main.xml` de `org.cezbyte.launcher` repete a lista (o teste confere), `linux/configure` a copia para o Kickoff e `9998-zyos` acrescenta o Calamares no Live.
- `panel.opacity` por script não tem efeito no Plasma 6.3.4. Sem desfoque, o Plasma usa os SVGs sólidos do tema.

- `/usr/lib/os-release` e o `main.xml` do Kickoff usam `dpkg-divert`; os originais ficam em `/usr/share/zyos/debian`.
- Evidências da CI: o ambiente Claude `zyos-test` libera `productionresultssa8` e `productionresultssa1.blob.core.windows.net`; o GitHub pode usar outros.

## Erros, bloqueios e verificação
- **Problemas conhecidos:**
  - Contêiner Claude: sem `/dev/kvm`, Docker parado e `deb.debian.org` recusado. `make iso` e `make test` dependem da CI.
  - Desfoque acelerado não comprovado: laboratório e CI renderizam por software.
- **Comandos de validação:**
  - Tema: `make theme-check`
  - Interface: `python3 desktop/test.py` e `python3 apps/tests/test_developer.py` (requerem PySide6)
  - ISO: `make doctor && make iso && make checksums && make test`
  - Cenário isolado: `python3 tests/next/boot.py uefi usb`
