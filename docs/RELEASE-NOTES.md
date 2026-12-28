# ZyOS 1.0.0-alpha.7 · CEZBYTE

Candidata de engenharia para máquinas virtuais. Perfil estático por padrão. O ZyOS Motion permite importar offline, recortar, ajustar a qualidade, pré-visualizar e escolher fundos independentes. A coleção CEZBYTE inclui cinco animações. O ZyOS Doctor acrescenta diagnósticos de vídeo, energia e movimento.

Consulte [Motion](MOTION-REPORT.md), [testes](TEST-REPORT.md) e [problemas conhecidos](KNOWN-ISSUES.md). Extraia o ZIP do Actions antes de conferir o SHA-256 da imagem. A gravação raw da imagem híbrida corresponde ao modo DD do Rufus. Nenhuma gravação física foi executada nesta rodada.

# ZyOS 1.0.0-alpha.6 · CEZBYTE

Candidata de engenharia para laboratório. Valide em VM descartável antes de qualquer instalação. Use a imagem híbrida em modo DD no Rufus. Confira o SHA-256 da ISO completa em ISO-SHA256.txt no artefato ou no [manifesto da candidata](evidencias/alpha6/SHA256SUMS.txt).

- Integração offline do GRUB por firmware, testes de instalação e novos diagnósticos em `zyos doctor`.
- ZyScript, Zynsole e Zyrchives preservam os aplicativos KDE e seus comandos originais.
- Compilação adaptativa opcional, perfis de energia, vídeo de bloqueio e widgets sob demanda.
- Black Glass conferido contra o manifesto da Alpha 5. Sem nova assinatura criptográfica da CEZBYTE.

Consulte os [testes](TEST-REPORT.md), o [desempenho](PERFORMANCE-REPORT.md) e as [ressalvas](KNOWN-ISSUES.md). Os registros abaixo são históricos.

# ZyOS 1.0.0-alpha.5 · CEZBYTE

Prévia Linux x86-64 para teste em VM, com Debian 13 e Plasma Wayland.

## Novidades

- **Assinatura CEZBYTE com a logo oficial** no rodapé do menu iniciar e o nome na tela de instalação. Sobre e Ajustes já traziam o crédito.
- **Teste novo da tela de instalação**, que acusa erro de montagem antes de gerar a ISO.

| Assinatura no menu iniciar | Assinatura na instalação |
| --- | --- |
| ![Menu iniciar com a logo e o nome CEZBYTE no rodapé](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/25-assinatura-menu.webp) | ![Tela de instalação com a logo e o nome CEZBYTE](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/26-assinatura-instalador.webp) |

### Desde a Alpha 4

- **Vidro de verdade no sistema:** no gerenciador de arquivos, título, ferramentas e lateral formam uma folha única de vidro, com a lista sólida para ler bem. Personalização, Ajustes, Boas-vindas e Developer Center seguem o mesmo desenho.
- **Menu iniciar, barra e Central mais transparentes**, com luz na borda superior. O vidro continua quando uma janela encosta na barra.
- **Central pronta no primeiro clique**, já no tamanho certo.
- **Correções da auditoria:** acentos no Developer Center, avisos da Personalização e reconstrução da ISO no Windows.

| Menu iniciar | Arquivos |
| --- | --- |
| ![Menu iniciar de vidro sobre o papel de parede](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/20-menu-vidro.webp) | ![Gerenciador de arquivos com lateral de vidro](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/22-arquivos-vidro.webp) |
| **Central de controle** | **Personalização** |
| ![Central de controle de vidro com rede e brilho](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/21-central-vidro.webp) | ![Personalização com papéis de parede sobre vidro](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/23-personalizacao-vidro.webp) |
| **Developer Center** | **Login** |
| ![Developer Center com fundo de vidro](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/24-developer-center-vidro.webp) | ![Tela de login escura com foco amarelo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/design/screenshots/19-login.webp) |

## Comparação com as versões anteriores

| Alpha 1 | Alpha 2 | Alpha 3 | Alpha 4 | Alpha 5 |
| --- | --- | --- | --- | --- |
| ![Área de trabalho da Alpha 1, azul, com tema Breeze](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.1-desktop.webp) | ![Área de trabalho da Alpha 2, com cores CEZBYTE e ícones Breeze](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.2-desktop.webp) | ![Área de trabalho da Alpha 3, com Black Glass e ícones próprios](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.3-desktop.webp) | ![Área de trabalho da Alpha 4, com título, ferramentas e lateral em uma folha única](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.4-desktop.webp) | ![Área de trabalho da Alpha 5](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.5-desktop.webp) |
| ![Boot da Alpha 1, só com o nome](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.1-boot.webp) | ![Boot da Alpha 2, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.2-boot.webp) | ![Boot da Alpha 3, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.3-boot.webp) | ![Boot da Alpha 4, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.4-boot.webp) | ![Boot da Alpha 5, com a logo](https://raw.githubusercontent.com/Zybyte0retr0/ZyOS-Test/v1.0.0-alpha.5/docs/galeria/1.0.0/alpha.5-boot.webp) |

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

Memória medida em laboratório na Alpha 3: 642 MiB em repouso, contra 645,5 MiB na Alpha 2. As Alphas 4 e 5 ainda não foram medidas; elas carregam a Central no início da sessão e tendem a usar mais. 

## Como testar

Baixe a ISO e confira ISO-SHA256.txt antes de iniciar. Se a imagem estiver dividida, siga INSTALLATION.md. Use 4 GiB de memória como ponto de partida. No Rufus, prefira o modo DD após backup: a gravação apaga a unidade. Pressione Esc nos primeiros quatro segundos do GRUB para ver o menu. Tente Gráficos seguros em caso de tela preta.

## Ainda sem validação

A instalação completa foi testada com uma ISO da Alpha 3 e não foi repetida nesta versão. O vidro foi visto em máquina virtual, sem placa de vídeo real; em vídeo por software, o padrão automático usa superfícies sólidas.

Máquina física, Secure Boot, Rufus, aceleração por GPU, criptografia, dual boot, Wi-Fi, Bluetooth, som e bateria na Central, dois monitores e leitor de tela. No sistema instalado, atualizações do GRUB não são regravadas no disco. Não instale em um computador com dados importantes.

O manifesto de pacotes, os registros e as capturas acompanham a versão. Consulte TEST-REPORT.md para o escopo. As versões anteriores continuam disponíveis separadamente.

## Validação da candidata Alpha 6

O [build f641718](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964) inclui as correções da prévia de vídeo e da verificação de primeira sessão. Use a soma de docs/evidencias/alpha6/SHA256SUMS.txt. Os ajustes posteriores no laboratório reutilizam essa ISO. O primeiro artefato 65f1c20 tem o mesmo nome e uma soma diferente. Consulte o estado de cada etapa no relatório de testes desta branch.
