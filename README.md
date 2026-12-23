# ZyOS · CEZBYTE

**Linux x86-64 para programação e desenvolvimento assistido por IA** · 1.0.0-alpha.2

O ZyOS Linux usa Debian 13, Plasma 6 e ferramentas próprias da CEZBYTE. A imagem Live serve para experimentar o sistema sem instalar. Esta linha é experimental. Faça os primeiros testes em uma máquina virtual descartável.

[Versões e downloads](https://github.com/Zybyte0retr0/ZyOS-Test/releases) · [Validação](docs/TEST-REPORT.md) · [Instalação](docs/INSTALLATION.md) · [Rufus](docs/RUFUS.md) · [Compatibilidade](docs/HARDWARE-COMPATIBILITY.md) · [Problemas conhecidos](docs/KNOWN-ISSUES.md)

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
