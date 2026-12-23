# ZyOS 1.0.0-alpha.3 · CEZBYTE

Prévia Linux x86-64 para teste em VM, com Debian 13 e Plasma Wayland.

## Novidades

- **O instalador volta a abrir.** Nas Alphas 1 e 2, um erro de configuração o encerrava antes da primeira tela. Senhas válidas passam a ser aceitas e o fuso inicial é São Paulo.
- **Menu iniciar próprio**, com busca, aplicativos fixados, recentes e energia, pelo mouse ou pelo teclado.
- **Central de controle**, com rede, som, brilho, bateria, modo noturno e Não perturbe. Cada módulo só aparece se o recurso existe na máquina.
- **Personalização** de papel de parede, vidro, movimento, contraste e barra.
- Ícones, sete papéis de parede novos e fonte Inter. Login, bloqueio e instalador com a mesma identidade.

| Menu iniciar | Central de controle e notificações |
| --- | --- |
| ![Menu iniciar com aplicativos fixados e recentes](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/17-menu-ultra.webp) | ![Central com rede e brilho ao lado de duas notificações](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/05-notificacoes-ultra.webp) |
| **Personalização** | **Visão geral** |
| ![Página de personalização com papéis de parede](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/12-personalizacao.webp) | ![Visão geral das janelas](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/18-visao-geral-ultra.webp) |
| **Arquivos** | **Login** |
| ![Gerenciador de arquivos com pastas amarelas](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/07-arquivos.webp) | ![Tela de login escura com foco amarelo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/design/screenshots/19-login.webp) |

## Comparação com as versões anteriores

| Alpha 1 | Alpha 2 | Alpha 3 |
| --- | --- | --- |
| ![Área de trabalho da Alpha 1, azul, com tema Breeze](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.1-desktop.webp) | ![Área de trabalho da Alpha 2, com cores CEZBYTE e ícones Breeze](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.2-desktop.webp) | ![Área de trabalho da Alpha 3, com Black Glass e ícones próprios](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.3-desktop.webp) |
| ![Boot da Alpha 1, só com o nome](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.1-boot.webp) | ![Boot da Alpha 2, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.2-boot.webp) | ![Boot da Alpha 3, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.3/docs/galeria/1.0.0/alpha.3-boot.webp) |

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

Em laboratório, a memória em repouso ficou em 642 MiB, contra 645,5 MiB na Alpha 2. Abrir o menu e a central uma vez acrescenta cerca de 79 MiB.

## Como testar

Baixe a ISO e confira ISO-SHA256.txt antes de iniciar. Se a imagem estiver dividida, siga INSTALLATION.md. Use 4 GiB de memória como ponto de partida. No Rufus, prefira o modo DD após backup: a gravação apaga a unidade. Pressione Esc nos primeiros quatro segundos do GRUB para ver o menu. Tente Gráficos seguros em caso de tela preta.

## Ainda sem validação

Máquina física, Secure Boot, Rufus, aceleração por GPU, criptografia, dual boot, Wi-Fi, Bluetooth, som e bateria na Central, dois monitores e leitor de tela. No sistema instalado, atualizações do GRUB não são regravadas no disco. Não instale em um computador com dados importantes.

O manifesto de pacotes, os registros e as capturas acompanham a versão. Consulte TEST-REPORT.md para o escopo. As versões anteriores continuam disponíveis separadamente.
