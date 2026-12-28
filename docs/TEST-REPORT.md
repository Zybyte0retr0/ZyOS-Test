# Relatório de validação · Alpha 7

## Candidata 1fa377d

A [matriz curta 52292963088](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088) aprovou CD-ROM e USB raw em BIOS e UEFI, duas instalações offline, comparação Live de 176 lançamentos e galeria. Os quatro jobs conferiram o [mesmo hash](evidencias/alpha7/SHA256SUMS.txt) da ISO. A candidata tem 1.958.705.152 bytes, 3.014.656 a mais que a Alpha 6 (+0,15%). O manifesto registra a imagem extraída.

[BIOS](evidencias/alpha7/52292963088-bios.md) e [UEFI](evidencias/alpha7/52292963088-uefi.md) completaram seis boots por instalação, sem ISO. Incluíram APT, GRUB, credencial, alternância e retorno do kernel, persistência, quatro aplicativos, widget e bloqueio com e sem vídeo. O teste funcional com vídeo de duas cores mediu 1.383 ms em BIOS e 555 ms em UEFI. O resultado BIOS supera a meta de 800 ms.

A [prova complementar 52294909100](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52294909100/job/161727261227) confirmou bloqueio por inatividade, retorno com vídeo em 752 ms, recuperação após corrupção e remoção, mudanças de quadro no desktop em 1280 × 800 e em 1024 × 768 e ausência de processos externos de conversão ao terminar. [Eventos](evidencias/alpha7/52294909100-recovery.txt). Não foi usado desbloqueio por console. As credenciais descartáveis ficaram fora das capturas.

## Primeira integração 6cffacc

A [execução 52209736953](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52209736953) aprovou as quatro combinações de boot Live, a comparação com a Alpha 6, as duas instalações e a publicação da galeria. ISO híbrida de 1.958.623.232 bytes (+2.932.736 bytes, +0,15%). Os dois jobs de instalação e o comparativo verificaram o mesmo [SHA-256](evidencias/alpha7/6cffacc-SHA256SUMS.txt). Nenhum teste gravou um disco físico.

Em [BIOS](evidencias/alpha7/52209736953-bios.md) e [UEFI](evidencias/alpha7/52209736953-uefi.md) cada instalação offline em KVM completou seis boots sem a ISO. O laboratório verificou GRUB, persistência, rede, APT, kernel 6.12.121 alternativo e retorno ao 6.12.122, autenticação, serviços, widget, bloqueio com vídeo e retorno ao fundo anterior. Zynsole, ZyScript, Zyrchives e Chromium responderam à sonda de janela. As capturas do [resumo das partições](galeria/1.0.0/alpha7/bios-summary.png) mostram os nomes em preto sobre fundo claro. Os tamanhos em cinza ainda têm contraste limitado.

### Instalações pareadas · BIOS

A [comparação instalada](evidencias/alpha7/52289500348-sessions.md) completou quatro boots e quatro autenticações por versão. Um temporizador do piloto Qt reportou timeout na página inicial após a aprovação do resumo em ambas as instalações. A instalação real concluiu e os dois sistemas iniciaram a partir dos discos. A partir de 0cfd4b5, a carga do piloto exige o executável Calamares, evita instâncias duplicadas e remove a variável de injeção dos filhos. Qualquer erro do piloto passa a encerrar a prova.

### Bloqueio por inatividade e falha de mídia

Na [prova de recuperação](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52289961554/job/161710821068), uma conta de laboratório em BIOS teve o bloqueio por inatividade configurado antes do login para um minuto, sem tolerância. O teste confirmou a mudança de quadros com vídeo válido e o retorno à sessão. O desbloqueio observado nesse caso levou 882 ms, acima da meta de 800 ms. Dois bloqueios manuais adicionais cobriram um MP4 substituído por bytes inválidos e o desaparecimento da pasta do clipe. A mesma sessão e o compositor continuaram responsivos e não sobraram processos FFmpeg ou FFprobe do usuário. O bloqueio estático final levou 566 ms até o retorno. [Eventos do teste](evidencias/alpha7/52289961554-recovery.txt). Esses testes confirmam a recuperação, sem substituir uma auditoria de segurança ou testar suspensão física.

A suíte local passou em 79 testes Python de aplicativos, dispositivos, EFI, teclado, laboratório, aceleração, inicialização, integração, mídia, personalização, editor e superfície Qt. A verificação adicional cobriu memória do laboratório, concorrência da galeria e integridade do Black Glass. O manifesto confirmou 205 arquivos idênticos à referência 42fa648 e 83 arquivos gerados em dia. Mais três testes passaram na extensão do laboratório, cobrindo o protocolo de recuperação, falha e retorno do player e redimensionamento com interrupção e troca de clipe. Veja o [ensaio de reprodução](MOTION-REPORT.md) e a [comparação de desempenho](PERFORMANCE-REPORT.md).

---

# Relatório de validação · ZyOS Linux

## Resistência · TESTADA EM VM

[Rodada de 20 reinicializações por firmware](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178586568) aprovada. A [auditoria independente](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52181309082) confirmou KVM, um disco por firmware, 25 identificadores distintos em cada VM instalada e 21 sessões gráficas por VM. Em cada sequência houve cinco boots de preparação e vinte ciclos adicionais. Os arquivos abaixo registram cada partida e o SHA-256 do log original.

| Firmware | Ciclos aprovados | Prompt serial | Login gráfico | Desbloqueio estático |
|---|---:|---:|---:|---:|
| [BIOS](evidencias/alpha6/52178586568-bios.md) | 20/20 | 21,2 s | 2.691 ms | 575 ms |
| [UEFI](evidencias/alpha6/52178586568-uefi.md) | 20/20 | 14,0 s | 2.905 ms | 584,5 ms |

Medianas somente dos ciclos 1 a 20. Todos os ciclos exigiram confirmação de login, resposta do painel, desbloqueio, serviços sem falha e arquivo persistente, com código de saída zero. O primeiro ciclo também verificou e removeu o relógio criado no quinto boot. Os tempos de prompt incluem o reinício desde a confirmação da etapa anterior. Não correspondem ao tempo até o desktop.

Na [comparação instalada corrigida](evidencias/alpha6/52179925038-sessions.md), os dois marcadores de conclusão, quatro logins e quatro desbloqueios por versão foram verificados. A tentativa 52179430526 foi descartada porque a Alpha 5 não continha o catálogo da Alpha 6 e o status do pipe não refletiu o erro. A correção preserva as verificações da candidata.

## Aplicativos e sessões

Na [prova complementar 52178999491](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178999491), os dois jobs registraram window-ok para zynsole, zyscript, zyrchives e chromium após a autenticação e os desbloqueios. Cada lançador exige janela desenhada e resposta ao ping EWMH. Leia os seis boots em [BIOS](evidencias/alpha6/52178999491-bios.md) e [UEFI](evidencias/alpha6/52178999491-uefi.md). A galeria f9d451c contém as capturas de login e do desktop desta execução. No Live, a [comparação independente](PERFORMANCE-REPORT.md) confirmou as 176 amostras de abertura no conjunto das duas versões, incluindo o menu.

## Instalação da candidata em KVM

Na [matriz curta 52177432676](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52177432676), os dois jobs de instalação passaram. A execução conjunta ficou vermelha porque o job de desempenho não obteve medições válidas do menu. A [auditoria independente](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52179183001) leu os logs originais e confirmou uma VM instalada por firmware, seis partidas distintas por disco e duas sessões gráficas completas em cada um. Consulte os registros de [BIOS](evidencias/alpha6/52177432676-bios.md) e [UEFI](evidencias/alpha6/52177432676-uefi.md).

O Calamares instalou sem rede num disco vazio de 32 GiB. Cada QEMU instalado partiu desse disco sem ISO. O teste verificou a recusa da senha incorreta, sudo autenticado, acesso negado à conta comum, root inicialmente bloqueado e recusa de su com a senha do usuário. O ensaio temporário de su com senha independente foi revertido e validado apenas na VM.

O arquivo de prova persistiu. A rede e os índices do APT funcionaram. Havia zero pacotes atualizáveis. O laboratório reinstalou o metapacote linux-image-amd64 e os pacotes do GRUB do firmware, regenerou initramfs e configuração do GRUB e verificou o estado do dpkg. O kernel anterior 6.12.121 foi escolhido por uma partida e a VM voltou ao 6.12.122. Não houve atualização de versão do kernel.

## Alpha 6 · mídia de 27/12/2026

A [execução 52158154964](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964) gerou a candidata [f641718](https://github.com/Zybyte0retr0/ZyOS-Test/commit/f641718). O [artefato 17995048265](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964/artifacts/17995048265) tem 1.957.249.034 bytes, incluindo os relatórios. A ISO isolada tem 1.955.690.496 bytes e [soma própria](evidencias/alpha6/SHA256SUMS.txt). A diferença para a Alpha 5 publicada é de 10.190.848 bytes (+0,52%). A primeira candidata da Alpha 6 tinha 16.384 bytes a mais.

- Quatro boots Live passaram. O empacotamento exige confirmação ZYOS_PASS para BIOS e UEFI em CD e USB. A galeria foi integrada em 8a8970d.
- Calamares em discos virtuais vazios sinalizou instalação concluída em 101,5 s na BIOS e 112,2 s na UEFI. Ambos os testes perderam acesso ao KVM ao criar a segunda VM. O sinal de conclusão atesta apenas a fase de instalação.
- O teste comparativo registrou parte da primeira VM Alpha 5. Os clientes Qt excederam o prazo da sonda e a VM seguinte falhou ao abrir o KVM. Essa execução não fornece comparação entre versões.
- O laboratório em e5a6996 confere as fontes da imagem, os manifestos e a soma independente. Ele verifica o acesso efetivo, a API KVM, a criação de uma VM vazia e o acelerador no QEMU antes de cada partida. A permissão adicional no executor do GitHub fica limitada ao UID que iniciou o teste. O benchmark exige KVM. Nos testes funcionais, a emulação é registrada explicitamente.

## Histórico das imagens anteriores

Ambiente de construção Debian 13 em Docker. Testes de interface em Qt offscreen cobrem duas janelas de preferências, o Developer Center, detecção de projeto, CLI e rejeição de parâmetros inválidos. O build verifica pacotes, tema no initramfs, assinatura do catálogo e referências BIOS/UEFI. O teste do navegador não usa credenciais.

A matriz automatizada usa QEMU q35, 2 vCPUs, 4096 MiB, VGA VirtIO, SeaBIOS ou OVMF, CD ou dispositivo xHCI usb-storage. O perfil DMI ZyOS-QA executa uma rotina como usuário comum dentro do Konsole e envia os resultados pela porta serial. O critério final requer compilação de C e C++, ambiente virtual Python, Node, clone Git local, HTTP em loopback e Chromium headless interpretando JavaScript. O teste observa o processo Dolphin e captura o vídeo. Não certifica a interação completa com cada aplicação.

Antes do resultado final, a rotina também confere o esquema e o tema Plasma CEZBYTE, um único painel, o perfil visual Performance, os cinco componentes da barra, os ícones CEZBYTE, a ausência de erros de QML nos plasmoides próprios, a versão informada por `zyos --version` e que um pedido de bloqueio não bloqueia a sessão Live. O build simula a remoção de pacotes feita pelo instalador. Isso não equivale a uma instalação.

O fluxo só prepara anexos após os quatro cenários. O estado de cada execução fica em Actions. A confirmação da interface exige inspeção das capturas. Instalação em disco, uso posterior, internet externa, monitores e equipamentos físicos precisam de validação separada. Não há metas de FPS ou RAM dadas como atingidas.

## Instalação em disco virtual

Em 23/12/2026, a ISO da Alpha 2 foi instalada em dois discos virtuais de 32 GB, um com BIOS e outro com UEFI, sem KVM. A mídia recebeu antes as correções do instalador desta linha (`slideshow`, dicionário de senhas e fuso) e um canal de comandos para o teste, porque a Alpha 2 publicada não abre o instalador.

- As duas instalações terminaram sem erro e iniciaram pelo disco, sem a mídia. Na UEFI, a entrada `ZyOS` foi criada no firmware.
- `fstab`, swap, idioma, fuso, nome da máquina, conta e rede corretos, sem serviços em falha.
- Login pela tela gráfica nas duas. Na BIOS, sudo aceitou a senha certa e recusou a errada, e um arquivo e uma configuração do usuário sobreviveram ao reinício.
- Não testado: atualização por APT (a VM não alcança os repositórios), particionamento manual, criptografia, dual boot e máquina física.

No mesmo dia, a ISO do commit `0542b2e`, já com o Black Glass, foi instalada sem nenhuma alteração em outros dois discos virtuais, BIOS e UEFI, somente pela tela. O instalador abriu, aceitou a senha, sugeriu São Paulo e concluiu. Os dois sistemas iniciaram pelo disco e o login abriu a área de trabalho.

O teste mostrou caixas de seleção invisíveis e legenda ilegível no instalador. As duas foram corrigidas depois, junto com a suspensão automática da sessão Live. A Alpha 3 inclui essas correções, passou nos quatro cenários de boot e não repetiu a instalação completa. Nela, as caixas corrigidas foram vistas apenas em componentes Qt isolados.

## Revisão de manutenção de 26/12/2026

O [Actions do Linux](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/51886330163) aprovou a revisão `9ecf4c5` da branch `engenharia/linux-confiabilidade`. O job de publicação foi pulado. A imagem de teste mantém o nome da Alpha 5. Use o hash para distingui-la da ISO publicada.

| Imagem | Bytes | SHA-256 |
| --- | ---: | --- |
| Alpha 5 publicada | 1.945.499.648 | `bf5af211dc25ccf01fc58947151c5973a1bc69749591093ffb45d4f44f434e4b` |
| Revisão de teste | 1.945.524.224 | `ae1b74d29c93f46256bf5d58edcf32dad8a925d23301ea613a4fd96b476659b8` |

A diferença entre imagens é de 24 KiB. O tempo de cada etapa do Actions inclui a inicialização e os testes até a saída do QEMU. UEFI/USB levou 34 s, BIOS/CD 31 s, UEFI/CD 33 s e BIOS/USB 34 s. Esses tempos não medem o tempo isolado de boot.

- O build verificou a tradução pt_BR com Qt e a abertura do Calamares. No contêiner local, o catálogo carregou os marcadores do fuso e do teclado. Falta chegar ao resumo pela interface em uma instalação completa da revisão.
- A validação de boot agora exige o quadro do Plymouth antes da sessão. O teste local reconheceu quatro PNGs iniciais da Alpha 5 publicada e recusou quatro da área de trabalho. Na nova revisão, os quatro testes automáticos passaram. Não houve inspeção visual dos novos PNGs, pois o armazenamento do Actions retornou HTTP 403 ao ambiente local.
- Os testes da CLI cobrem falha dos índices antes do upgrade e o diagnóstico do GRUB em Live, BIOS e UEFI. Um APT com índice local indisponível também retornou erro com a opção estrita. Não houve atualização em disco instalado nem alteração do carregador.
- O [Actions do Core e Web](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/51886330213) também passou. A comparação com `ad90d15` confirmou que os arquivos da interface, os recursos visuais, a tela de boot e o legado permanecem iguais.

## Retomada após a galeria a87c5f5

[52163127798](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52163127798) verificou o SHA da candidata f641718 com os testes e5a6996. Os dois discos instalados iniciaram sem ISO e preservaram o arquivo de teste. Os quatro primeiros boots BIOS foram aprovados. No quinto, a tela real de login mostrou ZyOS Lab e Plasma (Wayland), mas o teste não confirmou uma sessão Wayland ativa de labuser. O quadro sozinho não comprova o foco, a entrega de todas as teclas ou o resultado do PAM.

Na UEFI, o laboratório verificou a ESP, os pacotes e o GRUB, alcançou a rede e os índices APT, observou zero pacotes atualizáveis e reinstalou o carregador. Após regenerar o initramfs e o menu, carregou o kernel anterior 6.12.121 no lugar de 6.12.122. Uma nova leitura das variáveis interrompeu o teste com código 141. A reprodução em laboratório produziu os códigos 141 do produtor e 0 do grep no pipeline antigo com saída extensa. O estado do firmware daquela execução não pode ser reconstruído apenas desses códigos. Agora o teste espera o fim da leitura e verifica separadamente a entrada, o identificador da partição, o caminho e os arquivos.

O KVM permitiu a abertura em Python e recusou a criação da máquina pelo QEMU. Na segunda sonda BIOS, a ACL individual estava ausente com o mesmo inode e ctime diferente. Não há registro do processo responsável pela alteração. O laboratório associa o usuário do runner efêmero ao grupo kvm. O processo QEMU mantém o UID não privilegiado. Seleção TCG e medição KVM têm relatórios distintos.
