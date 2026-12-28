# ZyOS · CEZBYTE

**Linux x86-64 para programação e desenvolvimento assistido por IA** · 1.0.0-alpha.7 em validação

O ZyOS Linux usa Debian 13, Plasma 6 e ferramentas próprias da CEZBYTE. A imagem Live serve para experimentar o sistema sem instalar. Esta linha é experimental. Faça os primeiros testes em uma máquina virtual descartável.

[Versões e downloads](https://github.com/Zybyte0retr0/ZyOS-Test/releases) · [Validação](docs/TEST-REPORT.md) · [Instalação](docs/INSTALLATION.md) · [Rufus](docs/RUFUS.md) · [Compatibilidade](docs/HARDWARE-COMPATIBILITY.md) · [Problemas conhecidos](docs/KNOWN-ISSUES.md)

![Área de trabalho do ZyOS com o tema Black Glass](docs/design/screenshots/01-desktop.webp)

## Alpha 7 · ZyOS Motion

[Baixar candidata pelo GitHub Actions](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088/artifacts/18047789673) · [SHA-256](docs/evidencias/alpha7/SHA256SUMS.txt) · 1.958.705.152 bytes. Requer sessão no GitHub. Disponível até 04/01/2027 às 12h27 UTC. Extraia o ZIP e confira a ISO antes de usar. Para gravação raw, use o modo DD do Rufus. Validação em VM.

![Galeria real do ZyOS Motion com as cinco paisagens da CEZBYTE](docs/galeria/1.0.0/alpha7/motion-collection.png)

Abra **Configurações do Sistema → Bloqueio de tela → Aparência**. Escolha **ZyOS Motion Wallpaper** e abra **Galeria e editor**. Dá para recortar um vídeo, escolher um quadro de repouso, limitar resolução e FPS e preparar a prévia antes de aplicar. O desktop continua no Black Glass estático até você escolher o plugin e o modo de animação no próprio desktop. O SDDM continua independente.

| Alpha 6 | Alpha 7 |
|---|---|
| Até cinco segundos iniciais em sequências JPEG | Trecho livre ou vídeo completo em H.264 local sem áudio, com leitura dos clipes anteriores |
| Até 720p e 30 FPS | Perfis até 2160p e 60 FPS na conversão, conforme hardware e fonte |
| Animação no bloqueio | Galeria offline, vídeo opcional no desktop e retorno ao quadro estático |
| Diagnóstico de hardware e sessão | Diagnóstico de Motion, vídeo e energia com exportação local |

Para começar, use uma VM x86-64 descartável com 2 vCPUs, 4 GiB, vídeo VirtIO e disco virtual de 32 GiB. Não são requisitos mínimos. Veja o [guia de uso e limitações](docs/MOTION-REPORT.md), a [galeria](docs/galeria/1.0.0/alpha7/), a [comparação de desempenho](docs/PERFORMANCE-REPORT.md) e os [registros da candidata](docs/ALPHA7-RESUME.md). A Alpha 5 continua disponível na página de Releases.

## Candidata Alpha 6

A [imagem de engenharia](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964/artifacts/17995048265) vem do código `f641718`. O download temporário do Actions exige login e expira em 3 de janeiro de 2027. A ISO tem 1.955.690.496 bytes. Extraia o arquivo ZIP antes de [conferir o SHA-256](docs/evidencias/alpha6/SHA256SUMS.txt). O [relatório de validação](docs/TEST-REPORT.md) trata separadamente o boot Live, o instalador e o sistema em disco virtual. Use somente em VM descartável. A Alpha 5 continua disponível nas Releases.

**[Resultado da estabilização](docs/ALPHA6-FINAL.md)** · A candidata completou 20 reinicializações consecutivas em BIOS e 20 em UEFI, em discos virtuais separados. Confira [tempos de login, abertura de aplicativos e consumo de memória](docs/PERFORMANCE-REPORT.md). A validação física continua pendente.

- O menu oferece ZyScript, Zynsole e Zyrchives. Os comandos `kate`, `konsole` e `dolphin` continuam disponíveis.
- Consulte os [testes de arquivos](docs/ZYRCHIVES.md), a [política de autenticação](docs/AUTHENTICATION.md) e as [opções de personalização](docs/PERSONALIZATION.md).
- [Veja as capturas reais](docs/galeria/1.0.0/alpha6/) e [acompanhe o trabalho pendente](docs/ALPHA6-RESUME.md).

## Novidades da Alpha 5

- **Assinatura CEZBYTE com a logo oficial** no rodapé do menu iniciar e o nome na tela de instalação. Sobre e Ajustes já traziam o crédito.
- **Teste novo da tela de instalação**, que acusa erro de montagem antes de gerar a ISO.

| Assinatura no menu iniciar | Assinatura na instalação |
| --- | --- |
| ![Menu iniciar com a logo e o nome CEZBYTE no rodapé](docs/design/screenshots/25-assinatura-menu.webp) | ![Tela de instalação com a logo e o nome CEZBYTE](docs/design/screenshots/26-assinatura-instalador.webp) |

### Desde a Alpha 4

- **Vidro de verdade no sistema:** no gerenciador de arquivos, título, ferramentas e lateral formam uma folha única de vidro, com a lista sólida para ler bem. Personalização, Ajustes, Boas-vindas e Developer Center seguem o mesmo desenho.
- **Menu iniciar, barra e Central mais transparentes**, com luz na borda superior. O vidro continua quando uma janela encosta na barra.
- **Central pronta no primeiro clique**, já no tamanho certo.
- **Correções da auditoria:** acentos no Developer Center, avisos da Personalização e reconstrução da ISO no Windows.

| Menu iniciar | Arquivos |
| --- | --- |
| ![Menu iniciar de vidro sobre o papel de parede](docs/design/screenshots/20-menu-vidro.webp) | ![Gerenciador de arquivos com lateral de vidro](docs/design/screenshots/22-arquivos-vidro.webp) |
| **Central de controle** | **Personalização** |
| ![Central de controle de vidro com rede e brilho](docs/design/screenshots/21-central-vidro.webp) | ![Personalização com papéis de parede sobre vidro](docs/design/screenshots/23-personalizacao-vidro.webp) |
| **Developer Center** | **Login** |
| ![Developer Center com fundo de vidro](docs/design/screenshots/24-developer-center-vidro.webp) | ![Tela de login escura com foco amarelo](docs/design/screenshots/19-login.webp) |

Capturas reais em máquina virtual e em laboratório Plasma. [Todas as capturas](docs/design/screenshots/) · [Relatório do design](docs/design/REPORT.md)

## Comparação entre versões

| Alpha 1 | Alpha 2 | Alpha 3 | Alpha 4 | Alpha 5 |
| --- | --- | --- | --- | --- |
| ![Área de trabalho da Alpha 1, azul, com tema Breeze](docs/galeria/1.0.0/alpha.1-desktop.webp) | ![Área de trabalho da Alpha 2, com cores CEZBYTE e ícones Breeze](docs/galeria/1.0.0/alpha.2-desktop.webp) | ![Área de trabalho da Alpha 3, com Black Glass e ícones próprios](docs/galeria/1.0.0/alpha.3-desktop.webp) | ![Área de trabalho da Alpha 4, com título, ferramentas e lateral em uma folha única](docs/galeria/1.0.0/alpha.4-desktop.webp) | ![Área de trabalho da Alpha 5](docs/galeria/1.0.0/alpha.5-desktop.webp) |
| ![Boot da Alpha 1, só com o nome](docs/galeria/1.0.0/alpha.1-boot.webp) | ![Boot da Alpha 2, com a logo](docs/galeria/1.0.0/alpha.2-boot.webp) | ![Boot da Alpha 3, com a logo](docs/galeria/1.0.0/alpha.3-boot.webp) | ![Boot da Alpha 4, com a logo](docs/galeria/1.0.0/alpha.4-boot.webp) | ![Boot da Alpha 5, com a logo](docs/galeria/1.0.0/alpha.5-boot.webp) |

Mesmo teste automático, mesma máquina virtual, sem retoques. Ela não tem placa de vídeo, por isso as superfícies aparecem sólidas.

| | Alpha 1 | Alpha 2 | Alpha 3 | Alpha 4 | Alpha 5 |
| --- | --- | --- | --- | --- | --- |
| Instalador | Não abre | Não abre | Abre, com senhas válidas aceitas | Abre, com senhas válidas aceitas | Abre, com senhas válidas aceitas |
| Bloqueio da sessão Live | Trava após 5 minutos | Corrigido | Corrigido | Corrigido | Corrigido |
| Menu iniciar | Kickoff | Kickoff | Próprio, com busca e fixados | Próprio, com busca e fixados | Próprio, com busca e fixados |
| Central de controle rápida | Não | Não | Rede, som, brilho, bateria e Não perturbe | Rede, som, brilho, bateria e Não perturbe | Rede, som, brilho, bateria e Não perturbe |
| Ícones | Breeze | Breeze | CEZBYTE, com Breeze nos demais | CEZBYTE, com Breeze nos demais | CEZBYTE, com Breeze nos demais |
| Papéis de parede próprios | 0 | 1 | 8 | 8 | 8 |
| Perfis visuais | Não | Automático leve | Ultra, Balanceado e Performance | Ultra, Balanceado e Performance | Ultra, Balanceado e Performance |
| Alto contraste e movimento reduzido em um clique | Não | Não | Sim | Sim | Sim |
| Atualização do kernel por `zyos update` | Não | Sim | Sim | Sim | Sim |
| Tamanho da ISO | 1,72 GB | 1,93 GB | 1,95 GB | 1,95 GB | 1,95 GB |
| Vidro nas janelas do sistema | Não | Não | Só barra, menus e terminal | Também em Arquivos e nos aplicativos ZyOS | Também em Arquivos e nos aplicativos ZyOS |
| Assinatura CEZBYTE com a logo | Só o nome no boot | Boot e Sobre | Boot e Sobre | Boot e Sobre | Também no menu e na instalação |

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
