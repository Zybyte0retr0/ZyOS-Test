# ZyOS 0.4.3 · CEZBYTE

O ZyOS é um sistema operacional experimental para programação, desenvolvido pela **CEZBYTE**, com autoria de **Zybyte_retr0**. O **Core** usa kernel, carregadores, drivers e aplicativos próprios em x86-64. O **Web** simula o desktop no navegador com arquivos e configurações independentes da máquina virtual.

**[Kit para QEMU](https://github.com/Zybyte0retr0/ZyOS-Test/releases/download/v0.4.3/ZyOS-Core-0.4.3-QEMU.zip)** · [ISO BIOS e UEFI](https://github.com/Zybyte0retr0/ZyOS-Test/releases/download/v0.4.3/ZyOS-Core-0.4.3-x86_64.iso) · [SHA-256](https://github.com/Zybyte0retr0/ZyOS-Test/releases/download/v0.4.3/SHA256SUMS.txt) · [ZyOS.html](ZyOS.html) · [Compilar](BUILD.md)

[![Menu Iniciar do ZyOS Web em Oceano](docs/galeria/0.4.2/web-chromium-1024x768-oceano-iniciar.png)](docs/galeria/0.4.2/)

[Capturas da 0.4.2](docs/galeria/0.4.2/) · [Galeria 0.4.1](docs/galeria/0.4.1/) · [Galeria 0.4](docs/galeria/0.4/)

## Experimente

- **USB experimental**. [Rufus e validação](BUILD.md#iso-híbrida). Prefira o modo DD para BIOS e UEFI. A gravação apaga o pendrive. O modo ISO com FAT32 destina-se apenas a UEFI.

- **Core**. Baixe o ZIP do kit na Release. Confira o SHA-256, extraia em uma pasta nova e execute `iniciar.cmd` ou `sh iniciar.sh` com QEMU instalado. Use F3 para escrever, Ctrl+S para salvar e F10 seguido de Enter para desligar. Abra novamente o mesmo kit para recuperar a nota. A ISO avulsa sem o disco de dados abre em RAM.
- **Web**. Baixe o HTML original pelo botão de download do GitHub e abra o arquivo local offline. Clique no átomo, escolha Notas, escreva e salve. Feche e reabra no mesmo perfil, caminho e navegador. O IndexedDB depende da origem. Uma sessão privada pode perder tudo ao fechar mesmo que a gravação tenha funcionado. Se o armazenamento estiver bloqueado, use Exportar TXT antes de sair.
- **Programação**. No Core, F8 abre o editor e F11 executa o exemplo em Zy. No Web, use Arquivos, Código, Notas e Terminal sobre o mesmo volume virtual. O simulador não controla o computador nem executa o kernel da ISO.

## Resultados e limites

A [ISO híbrida](docs/evidencias/0.4.3/release.md) ocupa 504 KiB. Em QEMU/TCG, o desktop abriu com 5 MiB em BIOS e 48 MiB em UEFI. Os lançadores usam 64 MiB. Os [testes](docs/TESTES.md) distinguem medições, capturas e interação. O kit usa apenas dados sintéticos. A pasta distribuicao preserva a versão 0.4.2. Não há tag de versão estável.

O Core usa framebuffer de CPU em 1024 × 768, janelas com encaixe, cinco temas, fundo pessoal, vidro opcional e o jogo Circuito. A multitarefa é cooperativa e sem isolamento. A rede experimental funciona por HTTP e IP numérico. Faltam TLS, DNS, áudio, Wi-Fi, aceleração 3D e instalador. O carregador PE aceita um subconjunto de programas de console. [Jogos comerciais](zyos-core/GAMES.md) e aplicativos gráficos Windows não são suportados. Use apenas máquinas virtuais e programas confiáveis.

## Documentação

[Guia do Core](zyos-core/README.md) · [Arquitetura](docs/ARQUITETURA.md) · [Validação Web](docs/VALIDACAO-WEB.md) · [Compatibilidade PE](zyos-core/WINDOWS.md) · [Alterações](CHANGELOG.md) · [Continuidade](docs/CONTINUIDADE.md) · [Prioridades](ROADMAP.md) · [Créditos e licença pendente](LICENSES.md)
## Histórico de versões

- **0.4.1:** nova tela de inicialização com anéis que avançam pelas etapas reais do boot, papel de parede que segue o tema e preservação da imagem pessoal. Preferência salva após reiniciar (F9 e depois P).
- **0.4 · CEZBYTE:** ícones redesenhados com suavização, botão Iniciar com átomo próprio, Explorador transparente, cinco temas, "Desenvolvido por CEZBYTE" em Configurações, desenho de janelas mais rápido e o jogo Circuito.
- **0.3.1:** ISO reduzida de 518 para 390 KiB.
- **0.3:** ZyFS persistente, gerenciamento de memória por páginas, multitarefa cooperativa, Explorador, Configurações, editor e linguagem Zy, terminal com abas, carregador de .exe de console, rede TCP/IP própria e navegador.
- **0.2:** primeira interface no estilo Windows, fonte própria Zy Sans, visualizador hexadecimal com CRC32 e carregadores BIOS e UEFI próprios. ISO de 678 KiB.
- **0.1:** primeira versão feita do zero, com kernel em C e Assembly, área de trabalho gráfica, teclado, mouse, terminal e editor de notas.
