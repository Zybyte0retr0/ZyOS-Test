# Alpha 7 · Desempenho medido

## Candidata 1fa377d e Alpha 6 em Live

[Comparação final em KVM](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088/job/161727118874) · [tempos por abertura](evidencias/alpha7/52292963088-response.md). Duas vCPUs, 4 GiB e cinco boots diretos por versão em ordem alternada. Primeiro lançamento e mediana de dez reaberturas para cada cliente de teste. Motion desativado. A metodologia e a série anterior aparecem abaixo.

| Operação | Alpha 6 | Alpha 7 | Diferença | Melhoria % |
|---|---:|---:|---:|---:|
| Boot até autostart (ms) | 13806 | 13655 | -151.000 | +1.09% |
| Boot até painel (ms) | 15916 | 15865 | -51.000 | +0.32% |
| RAM (MiB) | 1065 | 1068 | +3.000 | -0.28% |
| CPU (%) | 0 | 0 | +0.000 | — |
| PSI memória some (ms) | 0 | 0 | +0.000 | — |
| Leitura CD (KiB) | 0 | 0 | +0.000 | — |
| CD ocupado (ms) | 0 | 0 | +0.000 | — |
| Zynsole · primeira (ms) | 536 | 527 | -9.000 | +1.68% |
| Zynsole · seguintes (ms) | 344.5 | 336.5 | -8.000 | +2.32% |
| ZyScript · primeira (ms) | 782 | 793 | +11.000 | -1.41% |
| ZyScript · seguintes (ms) | 393.5 | 389.5 | -4.000 | +1.02% |
| Zyrchives · primeira (ms) | 520 | 531 | +11.000 | -2.12% |
| Zyrchives · seguintes (ms) | 462 | 456 | -6.000 | +1.30% |
| Chromium · primeira (ms) | 1304 | 1233 | -71.000 | +5.44% |
| Chromium · seguintes (ms) | 692.5 | 701 | +8.500 | -1.23% |
| Configurações · primeira (ms) | 1112 | 1140 | +28.000 | -2.52% |
| Configurações · seguintes (ms) | 711.5 | 702 | -9.500 | +1.34% |
| Menu · primeira (ms) | 516 | 489 | -27.000 | +5.23% |
| Menu · seguintes (ms) | 146 | 148.5 | +2.500 | -1.71% |
| Developer Center · primeira (ms) | 463 | 446 | -17.000 | +3.67% |
| Developer Center · seguintes (ms) | 423.5 | 400 | -23.500 | +5.55% |
| Monitor · primeira (ms) | 806 | 798 | -8.000 | +0.99% |
| Monitor · seguintes (ms) | 556 | 563.5 | +7.500 | -1.35% |

## Sistema instalado · comparação com 6cffacc

[Sessões pareadas](evidencias/alpha7/52289500348-sessions.md) antes da manutenção em dois discos BIOS, mesmo executor KVM. A primeira sessão é uma observação. As seguintes são medianas de três novas partidas com o mesmo usuário em cada disco. Ordem fixa da Alpha 6 para a Alpha 7. Não há base para extrapolar diferenças pequenas. O prompt é serial, o login vai de Enter à resposta do Plasma e o desbloqueio exige o retorno da sessão.

| Operação | Alpha 6 | Alpha 7 | Diferença | Melhoria |
|---|---:|---:|---:|---:|
| Prompt (s) · primeira sessão | 15.4 | 15.5 | +0.1 | -0.65% |
| Prompt (s) · seguintes | 16.3 | 16.9 | +0.6 | -3.68% |
| Login (ms) · primeira sessão | 5667 | 5356 | -311 | +5.49% |
| Login (ms) · seguintes | 2676 | 2613 | -63 | +2.35% |
| Desbloqueio (ms) · primeira sessão | 577 | 572 | -5 | +0.87% |
| Desbloqueio (ms) · seguintes | 585 | 574 | -11 | +1.88% |

## Primeira integração 6cffacc e Alpha 6 em Live

[Ensaio pareado](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52209736953/job/161455022071) com o Motion desativado. Um executor KVM, 2 vCPUs e 4 GiB por VM, sem rede, cinco partidas por versão em ordem alternada. Kernel e initramfs carregados diretamente para a medição. Medianas de cinco partidas para sistema e repouso. Um primeiro lançamento e mediana de dez reaberturas por aplicativo, 176 observações ao todo. A sonda exige janela desenhada e resposta ao ping. Para o menu, mede a mudança visual sobre uma janela de controle e a confirmação com Esc. O percentual é positivo para redução de tempo ou consumo.

| Operação | Alpha 6 | Alpha 7 | Diferença | Melhoria % |
|---|---:|---:|---:|---:|
| Boot até autostart (ms) | 10603 | 10651 | +48.000 | -0.45% |
| Boot até painel (ms) | 12312 | 12259 | -53.000 | +0.43% |
| RAM (MiB) | 1064 | 1061 | -3.000 | +0.28% |
| CPU (%) | 0 | 0 | +0.000 | — |
| PSI memória some (ms) | 0 | 0 | +0.000 | — |
| Leitura CD (KiB) | 0 | 0 | +0.000 | — |
| CD ocupado (ms) | 0 | 0 | +0.000 | — |
| Zynsole · primeira (ms) | 387 | 367 | -20.000 | +5.17% |
| Zynsole · seguintes (ms) | 260 | 257.5 | -2.500 | +0.96% |
| ZyScript · primeira (ms) | 580 | 532 | -48.000 | +8.28% |
| ZyScript · seguintes (ms) | 279.5 | 284.5 | +5.000 | -1.79% |
| Zyrchives · primeira (ms) | 364 | 398 | +34.000 | -9.34% |
| Zyrchives · seguintes (ms) | 329.5 | 340.5 | +11.000 | -3.34% |
| Chromium · primeira (ms) | 862 | 941 | +79.000 | -9.16% |
| Chromium · seguintes (ms) | 551 | 603 | +52.000 | -9.44% |
| Configurações · primeira (ms) | 818 | 843 | +25.000 | -3.06% |
| Configurações · seguintes (ms) | 515.5 | 503.5 | -12.000 | +2.33% |
| Menu · primeira (ms) | 382 | 315 | -67.000 | +17.54% |
| Menu · seguintes (ms) | 136 | 132 | -4.000 | +2.94% |
| Developer Center · primeira (ms) | 326 | 326 | +0.000 | +0.00% |
| Developer Center · seguintes (ms) | 315 | 290 | -25.000 | +7.94% |
| Monitor · primeira (ms) | 634 | 659 | +25.000 | -3.94% |
| Monitor · seguintes (ms) | 424.5 | 422 | -2.500 | +0.59% |

Aberturas subsequentes de Zynsole, ZyScript e Zyrchives e disponibilidade do painel ficaram dentro das metas de 280, 320, 370 e 13.000 ms. O menu excedeu a meta em 2 ms e a RAM em 11 MiB. O Chromium teve o maior aumento absoluto nas reaberturas (+52 ms). Um único executor e uma estreia por aplicativo não permitem atribuir causalidade. Os zeros nos contadores de pressão de memória e de atividade do CD correspondem à janela amostrada. Não demonstram ausência de I/O durante todo o login.

### Repetição em outro executor

O [primeiro ensaio](evidencias/alpha7/52209736953-response.md) e a [repetição](evidencias/alpha7/52289999448-response.md) têm 176 aberturas cada. Cada par usa as mesmas duas ISOs. Os valores absolutos mudam entre executores. Para interpretar a diferença, compare as colunas da mesma rodada.

| Mediana | Alpha 6 · 1 | Alpha 7 · 1 | Alpha 6 · 2 | Alpha 7 · 2 | Meta |
|---|---:|---:|---:|---:|---:|
| Painel (ms) | 12312 | 12259 | 14069 | 14019 | 13000 |
| RAM (MiB) | 1064 | 1061 | 1059 | 1065 | 1050 |
| Menu (ms) | 136 | 132 | 144 | 142,5 | 130 |
| Zynsole (ms) | 260 | 257,5 | 305 | 319 | 280 |
| ZyScript (ms) | 279,5 | 284,5 | 330 | 356,5 | 320 |
| Zyrchives (ms) | 329,5 | 340,5 | 406,5 | 413,5 | 370 |
| Chromium (ms) | 551 | 603 | 612,5 | 701,5 | — |

A segunda rodada excedeu as metas de reabertura e painel. Nas duas rodadas, a disponibilidade do painel adiantou cerca de 50 ms. A diferença de RAM trocou de sinal. Com uma execução de aplicativos por versão em cada executor, as dez reaberturas na mesma VM não são dez máquinas independentes. O aumento no Chromium (+52 e +89 ms) merece investigação específica.

Na [prova com ordem invertida](evidencias/alpha7/52291781078-clients.md), o Chromium abriu primeiro em quatro partidas novas, com ordem 7, 6, 6, 7. A mediana da Alpha 7 foi 23 ms menor na primeira dupla e 28 ms maior na segunda. Os manifestos registram a mesma versão 156.0.8078.159 e os mesmos pacotes de Plasma, Dolphin, Kate e Konsole. A diferença depende da carga e da sequência. As duas provas anteriores continuam válidas para a ordem original. Mantivemos o isolamento do navegador e os serviços da sessão.

## Resistência da integração 6cffacc

| Firmware | Prompt mediana / p95 (s) | Login mediana / p95 (ms) | Desbloqueio mediana / p95 (ms) |
|---|---:|---:|---:|
| [BIOS](evidencias/alpha7/52289438690-bios.md) | 16,6 / 16,8 | 2880 / 3025 | 578,5 / 586 |
| [UEFI](evidencias/alpha7/52289438690-uefi.md) | 15,25 / 15,4 | 2710 / 2794 | 594 / 605 |

A [auditoria](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292495627) verificou cinco partidas de preparação e vinte reinicializações por firmware. A tabela usa somente os vinte ciclos de cada disco. O p95 corresponde à 19ª amostra ordenada.

## Processos e caches · Motion desativado

[Sonda separada](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52290443229/job/161712454220) em uma partida de cada versão, sem interferir nos tempos pareados. [Contadores completos](evidencias/alpha7/52290443229-profile.txt) de painel, repouso após 17 s e retorno de Zynsole, ZyScript e Zyrchives. Cada tripla de processos representa quantidade, soma do RSS em KiB e ticks acumulados dos processos vivos. Bibliotecas compartilhadas podem aparecer em vários RSS.

| No repouso | Alpha 6 | Alpha 7 |
|---|---:|---:|
| Serviços do usuário em execução | 27 | 27 |
| RSS dos processos com prefixo kwin_wayland (KiB) | 265920 | 265308 |
| RSS do plasmashell (KiB) | 468560 | 472576 |
| Processos kioworker | 2 | 2 |
| Leitura do CD após o painel até o repouso (KiB) | 0 | 0 |
| Leitura adicional durante os três clientes (KiB) | 9932 | 8648 |

Nenhuma amostra encontrou processos de Baloo, FFmpeg ou FFprobe do usuário. Dois workers KIO permaneceram nas duas versões. Os bytes dos caches consultados foram estáveis nas três coletas de cada versão, com 806.368 no Fontconfig e 412.633 no KSycoca. O padrão icon-cache* do usuário não retornou bytes. Isso não mede todos os caches do Qt. O compositor já estava ativo ao responder o painel. A sonda não separa seu tempo de partida. Os dados não justificam desligar serviços ou alterar KIO para reduzir alguns milissegundos.

Consulte os [custos da reprodução por CPU](MOTION-REPORT.md). As medições de aplicativos e painel não incluem o vídeo ligado.

---

# Desempenho da candidata Alpha 6

## Resistência da Alpha 6 instalada · KVM

Os vinte ciclos após a preparação de cada disco incluem SDDM, Plasma e bloqueio estático. O p95 é a 19ª observação em ordem crescente. Os jobs usam executores distintos. A diferença entre firmwares não demonstra vantagem de um sobre o outro.

| Firmware | Prompt mediana / p95 (s) | Login mediana / p95 (ms) | Desbloqueio mediana / p95 (ms) |
|---|---:|---:|---:|
| [BIOS](evidencias/alpha6/52178586568-bios.md) | 21,2 / 21,5 | 2.691 / 2.789 | 575 / 579 |
| [UEFI](evidencias/alpha6/52178586568-uefi.md) | 14,0 / 14,2 | 2.905 / 3.101 | 584,5 / 594 |

## Sistema instalado · TESTADA EM VM

[Sessões pareadas](evidencias/alpha6/52179925038-sessions.md) antes da manutenção em dois discos BIOS, mesmo executor KVM. A primeira sessão é uma observação. As seguintes são medianas de três novas partidas com o mesmo usuário em cada disco. Ordem fixa da Alpha 5 para a Alpha 6. Não há base para extrapolar diferenças pequenas. O prompt é serial, o login vai de Enter à resposta do Plasma e o desbloqueio exige o retorno da sessão.

| Operação | Alpha 5 | Alpha 6 | Diferença | Melhoria |
|---|---:|---:|---:|---:|
| Prompt (s) · primeira sessão | 17.1 | 16.5 | -0.6 | +3.51% |
| Prompt (s) · seguintes | 17.6 | 17.4 | -0.2 | +1.14% |
| Login (ms) · primeira sessão | 5350 | 5484 | +134 | -2.50% |
| Login (ms) · seguintes | 2630 | 2605 | -25 | +0.95% |
| Desbloqueio (ms) · primeira sessão | 585 | 589 | +4 | -0.68% |
| Desbloqueio (ms) · seguintes | 587 | 593 | +6 | -1.02% |

## Alpha 5 e Alpha 6 em Live · TESTADA EM VM

[Comparativo 52178842432](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178842432) em KVM no mesmo runner, 2 vCPUs, 4 GiB, VirtIO sem 3D, sem rede. Cinco boots por versão em ordem alternada, com o kernel e o initramfs de cada ISO carregados diretamente. Boot até painel mede a resposta do Plasma via D-Bus. RAM é a diferença entre MemTotal e MemAvailable. CPU, pressão de memória e leitura do CD são observações de cinco segundos em repouso, após 12 segundos de espera. Medianas zero não indicam inatividade permanente.

As janelas XWayland precisam desenhar conteúdo e responder ao ping. A primeira abertura é uma observação por cliente. As dez seguintes usam a mediana, sem limpar caches. Para o menu foram exigidas abertura e volta ao quadro de controle por Esc em onze tentativas de cada versão. Veja [método](SESSION-PERFORMANCE.md) e [séries](evidencias/alpha6/52178842432-response.md). A diferença é Alpha 6 menos Alpha 5. Melhoria positiva indica redução.

| Operação | Alpha 5 | Alpha 6 | Diferença | Melhoria % |
|---|---:|---:|---:|---:|
| Boot até autostart (ms) | 11552 | 11756 | +204.000 | -1.77% |
| Boot até painel (ms) | 13311 | 13615 | +304.000 | -2.28% |
| RAM (MiB) | 1057 | 1070 | +13.000 | -1.23% |
| CPU (%) | 0 | 0 | +0.000 | — |
| PSI memória some (ms) | 0 | 0 | +0.000 | — |
| Leitura CD (KiB) | 0 | 0 | +0.000 | — |
| CD ocupado (ms) | 0 | 0 | +0.000 | — |
| Zynsole · primeira (ms) | 402 | 423 | +21.000 | -5.22% |
| Zynsole · seguintes (ms) | 303.5 | 304.5 | +1.000 | -0.33% |
| ZyScript · primeira (ms) | 639 | 682 | +43.000 | -6.73% |
| ZyScript · seguintes (ms) | 336 | 343 | +7.000 | -2.08% |
| Zyrchives · primeira (ms) | 462 | 464 | +2.000 | -0.43% |
| Zyrchives · seguintes (ms) | 391 | 401 | +10.000 | -2.56% |
| Chromium · primeira (ms) | 1115 | 1066 | -49.000 | +4.39% |
| Chromium · seguintes (ms) | 602.5 | 592.5 | -10.000 | +1.66% |
| Configurações · primeira (ms) | 941 | 948 | +7.000 | -0.74% |
| Configurações · seguintes (ms) | 593.5 | 579 | -14.500 | +2.44% |
| Menu · primeira (ms) | 511 | 417 | -94.000 | +18.40% |
| Menu · seguintes (ms) | 275 | 139 | -136.000 | +49.45% |
| Developer Center · primeira (ms) | 395 | 405 | +10.000 | -2.53% |
| Developer Center · seguintes (ms) | 353 | 341 | -12.000 | +3.40% |
| Monitor · primeira (ms) | 678 | 677 | -1.000 | +0.15% |
| Monitor · seguintes (ms) | 482.5 | 480 | -2.500 | +0.52% |

O menu e o Chromium responderam mais cedo nas duas modalidades. O painel levou 304 ms a mais e a RAM subiu 13 MiB. Zynsole, ZyScript e Zyrchives demoraram mais nas duas modalidades. A abertura inicial de Configurações e Developer Center também piorou. No ensaio incompleto 52177432676, o painel tinha variado no sentido oposto. A ordem, os caches e a carga do executor limitam o alcance das diferenças pequenas. Estes dados não medem FPS, autonomia, RAM mínima ou desempenho de disco físico.

## Medições anteriores preservadas

Estes números pertencem à rotina funcional do Live em QEMU/KVM com 4 GiB e duas vCPUs. A sessão é medida até a entrada no autostart e inclui login automático. O terminal executa um comando marcador. Chromium roda sem janela. A memória disponível foi observada durante o teste. Não há medição de login com senha ou de mínimos de RAM nesta tabela.

| Operação | Primeira Alpha 6 · 65f1c20 | Candidata · f641718 |
|---|---:|---:|
| Sessão BIOS/CD | 18 s | 17 s |
| Sessão UEFI/CD | 19 s | 18 s |
| Sessão UEFI/USB | 21 s | 20 s |
| Zynsole até comando | 238 ms | 223 ms |
| Chromium headless | 659 ms | 499 ms |
| RAM disponível | 2.713 MiB | 2.706 MiB |
| Make sequencial | 256 ms | 227 ms |
| Compilação adaptativa | 143 ms | 130,5 ms |

Fontes [51953136742](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/51953136742) e [52158154964](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964). São execuções isoladas em máquinas do GitHub. A diferença de 44,1% pertence ao primeiro ensaio de compilação. Em [Zyrchives](ZYRCHIVES.md), o contêiner Debian sem tela registrou 225,40 ms para a listagem básica de 50 mil itens e 3.913,42 ms até a seleção completa no Dolphin.

## Compilação por escolha do usuário

Na raiz de um projeto Make confiável, rode `zyos-build --jobs-only` para consultar o limite sugerido ou `zyos-build` para compilar. Os argumentos adicionais são do GNU Make. Confira se o projeto suporta execução paralela. O Make original continua disponível para compilações sequenciais.

A ferramenta calcula o número de tarefas antes da execução, respeitando a afinidade e as cotas de CPU e memória do cgroup v2. Em máquinas com mais de dois processadores lógicos disponíveis, reserva capacidade equivalente a um. O teto é de oito tarefas, com um orçamento estimado de 768 MiB por tarefa e reserva de 1 GiB. Estes valores não impõem limites rígidos. Com pressão PSI média em dez segundos de pelo menos 2% na memória ou 10% na E/S, a ferramenta sugere uma tarefa. Se não houver PSI, usa CPU e RAM. O processo e seus filhos recebem um acréscimo de 5 no valor nice. Isso não altera o agendador global, os serviços ou a configuração do compositor.

## Ensaio A/B reproduzível

Em Debian amd64, como usuário comum com GCC e Make, rode `python3 tests/next/test_performance.py`. O ensaio gera oito unidades C de 32 funções cada em uma pasta temporária, recompila todas com GCC -O2 e compara o SHA-256 dos oito objetos a cada rodada. A ordem é A, B, B, A para reduzir o efeito do aquecimento de cache. A usa `make -j1` e B usa `zyos-build`. Os tempos incluem o custo do script. Não há alteração permanente da configuração entre as rodadas.

| Ambiente | A, ms | B, ms | Medianas A / B |
| --- | --- | --- | --- |
| Contêiner de desenvolvimento, GCC 14.2.0, cota de 4 CPUs, B com 3 tarefas | 408 e 424 | 235 e 208 | 416 / 221,5 ms |

A medição acima é um ensaio local curto. O ganho observado nesse projeto não demonstra aceleração de uso geral, de jogos ou do hardware dos notebooks. A suíte não impõe um limiar de velocidade em runners compartilhados.

## VM de controle

Somente na VM de teste com DMI `ZyOS-QA`, a rotina `/usr/local/lib/zyos/performance` coleta a linha de base na sessão já aberta, antes da compilação. O arquivo serial contém as linhas `PERF_DETAIL` e um resumo JSON em `ZYOS_PERF`. A carga prévia da suíte inclui Chromium e Konsole. Não é uma medição de desktop ocioso.

- Os detalhes incluem systemd-analyze time, blame e critical-chain, memória livre, contagem de processos, maiores RSS, CPU média por processo, vmstat e pressão de CPU, memória e disco. Valores indisponíveis ficam ausentes, vazios ou nulos.
- Sem iostat, os contadores do kernel mostram por dispositivo os setores lidos, os setores gravados e os milissegundos ocupados desde o boot. Discos virtuais não caracterizam um HD mecânico.
- O relatório registra a contagem de serviços em falha e de linhas dos últimos cem erros do kernel, sem transcrever o diário. O RSS do KWin pode incluir memória compartilhada.
- `konsole_ms` vai do início do processo separado à execução de um comando na sessão, com sondagem a cada 10 ms. `chromium_ms` mede o processo headless completo até encerrar após JavaScript local em perfil temporário com sandbox. Nenhum dos dois mede apresentação do primeiro quadro.
- `zram_mib` soma as capacidades existentes. `zram_trial_mib` calcula para ensaio futuro um quarto da RAM, limitado a 2 GiB. Sem dados comparáveis de pressão sustentada e latência de disco, a candidata não ativa swap adicional automaticamente. Não há alteração de sysctl.

Pendentes de laboratório físico incluem autonomia, latência interativa sob carga, desempenho do compositor acelerado, custo da ZRAM, HD rotativo e medição de abertura a frio.

## Diagnóstico de 52163127798

No sistema instalado em TCG, o quinto boot da BIOS demorou 65,6 s até o prompt serial e o terceiro boot da UEFI demorou 84,4 s até esse mesmo ponto. A BIOS usava 6.12.122 e a UEFI, 6.12.121. São amostras com caminhos diferentes. A tentativa de benchmark KVM falhou na sonda, sem números comparáveis. Os ensaios posteriores medem separadamente a interface em XWayland e a resposta ao envio da senha em uma sessão instalada. O tempo da sondagem do acelerador é excluído.
