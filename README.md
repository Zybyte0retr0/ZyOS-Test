# ZyOS · CEZBYTE

**Linux x86-64 para programação e desenvolvimento assistido por IA** · 1.0.0-alpha.3

O ZyOS Linux usa Debian 13, Plasma 6 e ferramentas próprias da CEZBYTE. A imagem Live serve para experimentar o sistema sem instalar. Esta linha é experimental. Faça os primeiros testes em uma máquina virtual descartável.

[Versões e downloads](https://github.com/Zybyte0retr0/ZyOS-Test/releases) · [Validação](docs/TEST-REPORT.md) · [Instalação](docs/INSTALLATION.md) · [Rufus](docs/RUFUS.md) · [Compatibilidade](docs/HARDWARE-COMPATIBILITY.md) · [Problemas conhecidos](docs/KNOWN-ISSUES.md)

![Área de trabalho do ZyOS com o tema Black Glass](docs/design/screenshots/01-desktop.webp)

## Novidades da Alpha 3

- **O instalador volta a abrir.** Nas Alphas 1 e 2 ele encerrava antes da primeira tela.
- **Black Glass:** menu iniciar, Central de controle, Personalização, ícones, papéis de parede, login e bloqueio com identidade própria sobre o Plasma.
- **Três perfis visuais**, alto contraste e movimento reduzido.

| Menu iniciar | Central de controle e notificações |
| --- | --- |
| ![Menu iniciar com aplicativos fixados e recentes](docs/design/screenshots/17-menu-ultra.webp) | ![Central com rede e brilho ao lado de duas notificações](docs/design/screenshots/05-notificacoes-ultra.webp) |
| **Personalização** | **Visão geral** |
| ![Página de personalização com papéis de parede](docs/design/screenshots/12-personalizacao.webp) | ![Visão geral das janelas](docs/design/screenshots/18-visao-geral-ultra.webp) |
| **Arquivos** | **Login** |
| ![Gerenciador de arquivos com pastas amarelas](docs/design/screenshots/07-arquivos.webp) | ![Tela de login escura com foco amarelo](docs/design/screenshots/19-login.webp) |

Capturas reais em máquina virtual e em laboratório Plasma. [Todas as capturas](docs/design/screenshots/) · [Relatório do design](docs/design/REPORT.md)

## Comparação entre versões

| Alpha 1 | Alpha 2 | Alpha 3 |
| --- | --- | --- |
| ![Área de trabalho da Alpha 1, azul, com tema Breeze](docs/galeria/1.0.0/alpha.1-desktop.webp) | ![Área de trabalho da Alpha 2, com cores CEZBYTE e ícones Breeze](docs/galeria/1.0.0/alpha.2-desktop.webp) | ![Área de trabalho da Alpha 3, com Black Glass e ícones próprios](docs/galeria/1.0.0/alpha.3-desktop.webp) |
| ![Boot da Alpha 1, só com o nome](docs/galeria/1.0.0/alpha.1-boot.webp) | ![Boot da Alpha 2, com a logo](docs/galeria/1.0.0/alpha.2-boot.webp) | ![Boot da Alpha 3, com a logo](docs/galeria/1.0.0/alpha.3-boot.webp) |

Mesmo teste automático, mesma máquina virtual, sem retoques.

| | Alpha 1 | Alpha 2 | Alpha 3 |
| --- | --- | --- | --- |
| Instalador | Não abre | Não abre | Abre, com senhas válidas aceitas |
| Bloqueio da sessão Live | Trava após 5 minutos | Corrigido | Corrigido |
| Menu iniciar | Kickoff | Kickoff | Próprio, com busca e fixados |
| Central de controle rápida | Não | Não | Rede, som, brilho, bateria e Não perturbe |
| Ícones | Breeze | Breeze | CEZBYTE, com Breeze nos demais |
| Papéis de parede próprios | 0 | 1 | 8 |
| Perfis visuais | Não | Automático leve | Ultra, Balanceado e Performance |
| Alto contraste e movimento reduzido em um clique | Não | Não | Sim |
| Atualização do kernel por `zyos update` | Não | Sim | Sim |
| Tamanho da ISO | 1,72 GB | 1,93 GB | 1,95 GB |

[Histórico completo](CHANGELOG.md)

## Começar

Selecione a prévia Linux da série 1.x quando disponível. A versão 0.4.3 pertence ao Core experimental e usa outro kernel. Compare o SHA-256 da ISO completa com ISO-SHA256.txt. Se a distribuição estiver dividida, siga o guia de reconstrução antes de gravar. Inicie com 2 vCPUs, 4 GiB e vídeo VirtIO como parâmetros de teste. Prefira DD no Rufus. A gravação apaga o destino. Para problemas de vídeo, escolha Gráficos seguros. Não há certificação física ou de Secure Boot.

## Ambiente de trabalho

- Plasma Wayland, KWin, XWayland e alternativa X11. Menu iniciar, Central de controle e Personalização usam os módulos reais do KDE. [Design e contraste](docs/DESIGN.md).
- Konsole, Bash, Kate, Neovim, Dolphin e Chromium do Debian com sandbox. A rede usa NetworkManager e o áudio usa PipeWire.
- Git, Python com venv, Node.js, npm, GCC, G++, CMake e GDB. O [Developer Center](docs/DEVELOPER-GUIDE.md) organiza projetos e perfis APT. Use `zyos doctor` para diagnóstico.
- [AI Workspace](docs/AI-WORKSPACE.md) consulta recursos locais e oferece instruções para ferramentas opcionais. Modelos e credenciais não acompanham a imagem.

## Engenharia

Em Debian amd64 com Docker, consulte [dependências e build](docs/BUILD.md). Execute `make doctor`, `make iso` e `make test`. Os anexos de uma versão aprovada incluem manifesto de pacotes, hashes, relatórios e capturas reais. Os logs de CI estão em [Actions](https://github.com/Zybyte0retr0/ZyOS-Test/actions/workflows/linux.yml).

[Arquitetura](docs/ARCHITECTURE.md) · [Drivers](docs/DRIVERS.md) · [Diagnóstico](docs/TROUBLESHOOTING.md) · [Recuperação](docs/RECOVERY.md) · [Continuidade](docs/IMPLEMENTATION-STATUS.md) · [Contribuir](CONTRIBUTING.md) · [Segurança](SECURITY.md) · [Licenças](docs/LICENSES.md)

## Acervo da CEZBYTE

[Core e Web 0.4.3](README-core.md) · [Galeria histórica](docs/galeria/0.4.2/) · [Código preservado](https://github.com/Zybyte0retr0/ZyOS-Test/tree/legacy-core-0.4.3)

A autoria do projeto é de Zybyte_retr0. A galeria e o simulador HTML documentam o Core histórico. Não representam o desktop Linux.
