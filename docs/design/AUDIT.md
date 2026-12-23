# Auditoria anterior ao Black Glass

Base: `v1.0.0-alpha.2` (`162f9d9`), lida em 2026-12-23. Debian 13, Plasma 6.3.6, KWin 6.3.6, Qt 6.8.

## O que já existia

| Área | Onde | Estado |
|---|---|---|
| Build da ISO | `linux/build`, `prepare`, `configure`, `export`, `image` | Funcional, 4 cenários QEMU na CI |
| Cores e formas | `desktop/theme/tokens.json` e `generate.py` | Fonte única para Plasma, Konsole, Plymouth e janelas próprias |
| Painel | Layout do look-and-feel `org.cezbyte.desktop` | Flutuante, 48 px, Kickoff, tarefas, bandeja e relógio nativos |
| Vidro | `zyos-visual` | Dois perfis, com volta segura ao opaco sem aceleração |
| Janelas próprias | `zyos-desktop`, `apps/` | PySide6, sem função simulada |
| Login | SDDM Breeze com fundo próprio | PAM sem alteração |

## Problemas encontrados

1. O instalador das Alphas 1 e 2 não abre (`key not found: slideshow`). Nenhum disco é tocado. Corrigido.
2. Nenhuma senha seria aceita no instalador: faltava o dicionário do `cracklib`. Corrigido.
3. Fuso inicial em Nova York. Corrigido para São Paulo.
4. Conteúdo do Calamares claro e "Sobre" ilegível, porque ele roda como root sem o esquema da sessão. Corrigido com `stylesheet.qss`.
5. Ícones do Breeze sem ligação com a marca. Substituídos nos aplicativos e pastas principais.
6. Sem acesso reunido a rede, som, brilho e energia. Resolvido pela Central de controle.
7. Opções de vidro, movimento e contraste só por comando. Resolvido pela Personalização.

## Limites do KWin 6.3

- Não há refração. O material usa desfoque, contraste e saturação do próprio KWin, mais brilho e borda desenhados no SVG do tema. Nenhum documento deve chamar isto de refração.
- O Breeze arredonda pouco o topo e não recorta o canto inferior das janelas. O KWin só ganhou recorte de cliente em versões posteriores. Um efeito externo exigiria compilar um módulo por versão do KWin, e não foi adotado.

## Riscos considerados

| Risco | Como foi tratado |
|---|---|
| Plasmoide próprio quebrar o painel | Usa os modelos nativos. Módulos carregados isoladamente. O Kickoff continua instalado |
| Texto ilegível sobre papel de parede claro | Contraste medido sobre branco, preto e amarelo em `desktop/test.py` |
| Desfoque caro em vídeo integrado | Perfil automático; sem aceleração, superfícies opacas |
| Atualização do Debian apagar ajustes | Arquivos próprios em pacotes próprios; `dpkg-divert` só onde inevitável |
