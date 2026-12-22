# Handoff — Claude → Codex

## Última atualização
- **Data/Hora:** 2026-12-22 17:53 UTC
- **Branch / Commit base:** `claude/nifty-volta-0xuzb6`, avançada por fast-forward até `next/linux` em `fcb2ecbe3d9818a1b30b2618e4eba73d97d0311b` (mesmo commit da tag `v1.0.0-alpha.1`)
- **Status geral:** Em andamento. Só a inspeção terminou, nenhum código da Alpha 2 foi escrito.

## Concluído
- [x] Conferidos remoto, árvore limpa, HEAD e tag da Alpha 1. A `next/linux` não avançou além da referência — nenhum arquivo alterado
- [x] Lidos documentação, overlay do desktop, build, testes e fluxo de publicação — nenhum arquivo alterado
- [x] Criado este arquivo — `handoff.md`

## Em andamento / Alterações parciais
- [ ] Laboratório local com Ubuntu 25.04 (Plasma 6.3) para inspecionar formatos do tema. Ainda não montado: falta rodar `apt-get update` e instalar `debootstrap`. Fica fora do repositório.

## Próximos passos (em ordem de prioridade)
1. Criar a fonte única de tokens CEZBYTE, o gerador com modo de verificação e o teste de divergência em `desktop/test.py` (§3 do prompt).
2. Gerar esquema KDE, tema Plasma, perfil Konsole e estilos de `zyos-desktop` e `center.py` a partir dos tokens. Hoje `center.py` tem cores azuis fixas no `setStyleSheet`.
3. Configurar painel flutuante de 48 px, lançador e tarefas centralizados e favoritos, de forma idempotente. Calamares só na sessão Live (§4.1).
4. Criar o wallpaper editável, a página Sobre com o crédito CEZBYTE e o perfil leve para renderização por software (§4.2 e §4.4).
5. Estender `qa`, `boot.py` e `linux/release` com as capturas `01-desktop.png` a `05-fallback.png` e as medições de RAM e tempo (§5).
6. Separar validação e promoção do artefato em `linux.yml`, atualizar `VERSION` e docs, e só então publicar (§6).

## Decisões técnicas e desvios
- O prompt pede trabalho em `next/linux`. Esta sessão Claude está configurada para enviar somente a `claude/nifty-volta-0xuzb6`. A integração em `next/linux` fica pendente.
- `linux.yml` só dispara por push em `main` e `next/linux`, por PR ou manualmente. Push nesta branch não gera ISO.
- Push em `next/linux` com `[preview]` na mensagem publica assim que o job `live` passa, sem revisão visual. Não use o marcador antes do passo 6.

## Erros, bloqueios e comandos de verificação
- **Problemas conhecidos:** no ambiente Claude não há `/dev/kvm`, o daemon Docker não está ativo e `deb.debian.org` é recusado pela rede. `make iso` e a matriz QEMU não foram executados aqui. `assets/cezbyte-logo.png` não existe no repositório, então vale a assinatura tipográfica.
- **Como validar o estado atual:** `git diff --stat v1.0.0-alpha.1` deve listar apenas `handoff.md`. Com PySide6: `python3 desktop/test.py` (não executado nesta sessão).

## Regras para o Codex ao retomar
- Leia o prompt "ZyOS 1.0.0 Alpha 2" (`ZyOS-Alpha-2-Prompt-Codex.md`, fornecido pelo proprietário e não versionado) para as regras globais e este `handoff.md` para o estado atual.
- Não reverta nem refaça os itens em "Concluído" sem motivo técnico explícito.
- Comece pelo item 1 de "Próximos passos".
