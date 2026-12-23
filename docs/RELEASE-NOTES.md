# ZyOS 1.0.0-alpha.2 · CEZBYTE

> [!WARNING]
> **O instalador não abre nas Alphas 1 e 2 publicadas.** Um erro de configuração o encerra antes da primeira tela, então nenhum disco é tocado. Use as duas somente como sistema Live, de preferência em máquina virtual. A correção está na branch de desenvolvimento e será publicada em uma próxima versão.

Prévia Linux x86-64 para teste em VM, com Debian 13 e Plasma Wayland.

## Novidades

- Tema CEZBYTE no painel, menu, janelas, Konsole e aplicativos próprios. Os temas Noite e Dia continuam disponíveis.
- Logo oficial no boot, no menu, na Central, no instalador e em Sobre o Sistema.
- A sessão Live não bloqueia mais a tela. Na Alpha 1 ela bloqueava após 5 minutos, sem senha para voltar.
- `zyos update` passa a receber kernels novos.
- Firmwares NVIDIA, Broadcom e de áudio Intel, microcódigos e Chromium em português.

## Como testar

Baixe a ISO e confira ISO-SHA256.txt antes de iniciar. Se a imagem estiver dividida, siga INSTALLATION.md. Use 4 GiB de memória como ponto de partida. No Rufus, prefira o modo DD após backup: a gravação apaga a unidade. Pressione Esc nos primeiros quatro segundos do GRUB para ver o menu. Tente Gráficos seguros em caso de tela preta.

## Ainda sem validação

Instalação completa, Secure Boot, Rufus, hardware físico, aceleração por GPU, desfoque do tema, telas de 1920×1080 e escala de 125%. RAM não medida. Comparação de desempenho com a Alpha 1 não realizada.

O manifesto de pacotes, os registros e as capturas acompanham a versão. Consulte TEST-REPORT.md para o escopo. A Alpha 1 e o Core 0.4.3 continuam disponíveis separadamente.
