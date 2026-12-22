# Handoff

## Contexto e objetivo atual
- **Resumo:** ZyOS é uma ISO Live Linux x86-64 (Debian 13 + Plasma 6). O objetivo é produzir, testar e publicar a pré-release `v1.0.0-alpha.2` com a identidade visual CEZBYTE: vidro fumê, foco amarelo e vermelho contido. Objetivo imediato: criar os tokens de design e o gerador do tema. **Nenhum código da Alpha 2 foi escrito ainda.**
- **Arquivos de referência:**
  - Especificação: `ZyOS-Alpha-2-Prompt-Codex.md`, em posse do proprietário. **Não está no repositório.** Os "§" abaixo se referem a ela.
  - Branch de trabalho: `claude/nifty-volta-0xuzb6`. Base: `fcb2ecbe3d9818a1b30b2618e4eba73d97d0311b`, que é a ponta de `next/linux` e a tag `v1.0.0-alpha.1`.
  - `docs/DESIGN.md`, `docs/TEST-REPORT.md`, `docs/KNOWN-ISSUES.md`, `docs/BUILD.md`, `docs/IMPLEMENTATION-STATUS.md`.
- **Atualizado em:** 2026-12-22 17:53 UTC

## Concluído e validado
- [x] Base conferida: `next/linux` não avançou além da referência, e a Alpha 1 está publicada como pré-release — nenhum arquivo alterado
- [x] Leitura do overlay, build, testes e fluxo de publicação — nenhum arquivo alterado
- [x] Handoff criado — `handoff.md` (única diferença em relação à tag da Alpha 1)

## Em andamento / Alterações parciais
- [ ] Nenhum arquivo de código pela metade.
- [ ] Laboratório local com Ubuntu 25.04 (`plucky`, para inspecionar o Plasma 6.3): só o `debootstrap` foi instalado no contêiner Claude. O chroot não foi criado e o script `plucky` não existe em `/usr/share/debootstrap/scripts`. É opcional, fica fora do repositório e se perde com o contêiner.

## Próximos passos (em ordem)
1. Criar a fonte única de tokens (§3) e um gerador com modo de verificação, em `desktop/` (nomes a definir). Em `desktop/test.py`, detectar divergência entre fonte e gerados e incluir o esquema CEZBYTE no teste de contraste (laço da linha 43, hoje só `ZyOSNoite` e `ZyOSDia`).
2. Gerar esquema KDE, tema Plasma e perfil Konsole. Trocar as cores fixas de `apps/overlay/usr/lib/zyos-dev/center.py:106-109` e as do Calamares em `linux/configure:42`.
3. Aplicar CEZBYTE só em perfis novos: `initialize()` em `desktop/overlay/usr/local/bin/zyos-desktop` (linha 42 aplica `ZyOSNoite`), `desktop/overlay/etc/skel/.config/kdeglobals` (hoje `BreezeDark`) e botão novo junto de Noite/Dia (linha 85). `desktop/test.py` fixa 25 e 11 botões (linha 13) e 2 comandos (linha 33): atualize junto.
4. Painel flutuante de 48 px com margem de 8 px, lançador e tarefas centralizados, favoritos reais, idempotente. Calamares somente na sessão Live (§4.1).
5. Desfoque e perfil leve automático para renderização por software (§4.2), Dolphin/Konsole/decorações (§4.3), wallpaper com fonte editável e página Sobre com "Desenvolvido por: CEZBYTE" (§4.4).
6. Estender `linux/overlay/usr/local/lib/zyos/qa`, `tests/next/boot.py` e `linux/release` com `01-desktop.png`, `02-menu.png`, `03-dev.png`, `04-sobre.png`, `05-fallback.png`, e medir RAM e tempo contra a Alpha 1 (§5).
7. Separar validação e promoção do artefato em `.github/workflows/linux.yml`, atualizar `VERSION`, README e docs, rodar a matriz, revisar as capturas e publicar (§6).

## Decisões técnicas e restrições importantes
- A especificação exige commits em `next/linux`. A sessão Claude só pode enviar para `claude/nifty-volta-0xuzb6`, então falta integrar esta branch em `next/linux`.
- `linux.yml` dispara por push em `main` e `next/linux`, por PR nos caminhos listados ou manualmente. Push na branch `claude/` não gera ISO.
- **Não use `[preview]` em commits antes do passo 7:** em `next/linux` ele publica assim que o job `live` passa, sem revisão visual.
- Não mover tags, não usar force-push nem reset destrutivo, não alterar a política da `main`, não dar escrita ao job de teste.
- Preservar Noite, Dia, temas personalizados, boot ZyOS/CEZBYTE, gráficos seguros, Wayland/X11, sandbox do Chromium e o Core 0.4.3. Não incluir ZyStore.
- Não remover asserções dos testes nem simular o sistema. Manter `ZYOS_REQUIRE_KVM=1` e o `setfacl` por cenário na CI.

## Erros, bloqueios e verificação
- **Problemas conhecidos:**
  - `assets/cezbyte-logo.png` não existe no repositório. Mantenha a assinatura tipográfica até o proprietário fornecer o arquivo.
  - Contêiner Claude: sem `/dev/kvm`; Docker instalado com daemon parado; `deb.debian.org` recusado pela rede (`connect_rejected, HTTP 403`); faltam `qemu-system-x86_64`, `xorriso`, `sqfstar` e PySide6 (`ModuleNotFoundError`).
  - Por isso `make doctor`, `make iso`, `make test` e `desktop/test.py` **não foram executados** nesta sessão. O último resultado da matriz é o da Alpha 1, na execução 51106216865 do Actions.
- **Comandos de validação:**
  - Estado atual: `git diff --stat v1.0.0-alpha.1` (deve listar só `handoff.md`)
  - Interface: `python3 desktop/test.py` e `python3 apps/tests/test_developer.py` (requerem PySide6)
  - ISO: `make doctor && make iso && make checksums && make test`
  - Cenário isolado: `python3 tests/next/boot.py uefi usb`
