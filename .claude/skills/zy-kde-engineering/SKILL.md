---
name: zy-kde-engineering
description: Integração do ZyOS com KDE Plasma 6, KWin, Qt 6 e Debian 13. Use ao criar ou alterar plasmoides, temas Plasma, layout do painel, configurações KDE, SDDM ou Plymouth do ZyOS.
---

# zy-kde-engineering

## Escopo
Tudo em `desktop/overlay`, `desktop/theme` e a parte gráfica de `linux/configure`.

## Contexto
A ISO usa Debian 13 com Plasma 6.3.6 e KWin Wayland, com X11 disponível. Perfis novos nascem de `/etc/skel` e do layout do tema global `org.cezbyte.desktop`.

## Regras técnicas
- O tema é gerado: altere `desktop/theme/tokens.json` ou `generate.py` e rode `make theme`. Nunca edite os arquivos gerados.
- Plasmoides próprios usam o prefixo `org.cezbyte.` e `X-Plasma-API-Minimum-Version` 6.0.
- Módulos `org.kde.plasma.private.*` não têm API estável. Isole cada um em um arquivo QML próprio, carregado por `Loader`, para que a falta de um não derrube o restante.
- Não altere arquivos de pacotes Debian. Se for inevitável, use `dpkg-divert` ou gatilho em `linux/configure`, com asserção.
- Fonte em kdeglobals usa o formato longo do Qt 6 (peso 400), já coberto por `desktop/test.py`.

## Boas práticas
- Confira a API no QML instalado da mesma versão antes de escrever.
- Prefira configuração e tema a código novo.
- Leia o journal do plasmashell depois de cada mudança.

## Restrições
- Não troque componentes do KDE por HTML ou por simulação.
- Não regrave escolhas do usuário em perfis existentes.
- Não adicione pacotes sem registrar tamanho e motivo.

## Critérios de aceitação
- `python3 desktop/test.py` passa.
- Sessão Plasma real abre sem erro de QML dos arquivos do ZyOS.
- Painel único depois de reabrir a sessão.
- Noite e Dia continuam funcionando.

## Referências
- https://develop.kde.org/docs/plasma/
- https://develop.kde.org/docs/plasma/theme/
- https://develop.kde.org/docs/features/configuration/
- `docs/design/DESIGN_SYSTEM.md`
