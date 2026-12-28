# ZyOS Motion · Alpha 7

Em Configurações do Sistema, abra Bloqueio de tela e escolha o fundo ZyOS Motion Wallpaper. Em Galeria e editor, selecione um original CEZBYTE ou importe um arquivo local. Ajuste o trecho, o quadro estático, o perfil, a resolução e a taxa de quadros. Prepare a prévia, use a seleção e aplique no painel do KDE. Para animar a área de trabalho, configure o mesmo plugin no menu de contexto do desktop, escolha o clipe e ative Contínuo. Para o retorno cinematográfico, escolha o mesmo clipe nas duas superfícies e Cinematográfico na configuração do desktop. Para voltar ao fundo original escolha Imagem e ZyOS Black Glass.

A continuidade usa um quadro pré-gerado e o retorno cinematográfico reproduz uma breve desaceleração da mídia no desktop. Não captura a sessão nem sincroniza exatamente o tempo entre os processos. O SDDM e os controles de autenticação permanecem nativos. O vídeo é opcional. Validação física pendente.

## Configuração por superfície

| Escolha | Comportamento |
|---|---|
| Clássico | O desktop conserva o Black Glass. O vídeo só aparece no bloqueio se o plugin for escolhido lá. |
| Continuidade | O desktop usa o quadro fixo da cópia selecionada. |
| Cinematográfico | A área de trabalho escuta o sinal de desbloqueio do ScreenSaver e desacelera a reprodução até a imagem escolhida. A sessão não espera a animação. |
| Contínuo | Reprodução no desktop com o usuário conectado. Esse modo requer escolha explícita. |
| Desempenho | Carrega diretamente o cartaz estático, sem abrir o reprodutor do desktop. O resultado atual é o mesmo da continuidade estática. |

Há um seletor por superfície. O modo de retorno é aplicado pelo plugin da área de trabalho. Para mover somente o desktop, deixe a tela de bloqueio em Imagem. Para vídeos independentes, selecione identificadores diferentes nos dois painéis. O painel do plugin oferece recorte proporcional com foco horizontal, ajuste e centralização, escurecimento do bloqueio, repetição contínua ou atenuada com o cartaz e reprodução única. O modo de redução de movimento usa o quadro estático dos vídeos novos. Mantenha o modo econômico para evitar reprodução na bateria.

No modo clássico sem o plugin ativo, o ZyOS não inicia os componentes do Motion. Os únicos processos de importação e prévia acompanham o editor. Os controles de login, relógio, acesso à sessão, teclado, energia e acessibilidade continuam sob responsabilidade do Plasma. O sistema não usa um relógio ou caixa de senha próprios sobre a tela de autenticação. Não há integração com vídeo privado no SDDM. A opção pública fica adiada até existir um caminho de aplicação independente do tema protegido com validação de segurança.

## Editor e armazenamento

![Editor de trecho local da Alpha 7](galeria/1.0.0/alpha7/motion-trim.png)

Selecione **Importar vídeo**, defina início e fim ou a duração completa. O quadro original é consultado sob isolamento. A reprodução interativa usa a cópia normalizada. Escolha o quadro fixo, veja a estimativa, ajuste o teto da cópia e clique em **Preparar prévia**. É possível interromper a preparação. **Usar seleção** publica a cópia preparada para a galeria e retorna o identificador. A configuração ativa só muda ao aplicar pelo KDE. Cancelar o KDE não apaga uma cópia já salva. A remoção de uma cópia da galeria é independente da aplicação do fundo. Remover todos os clipes pelo botão ou pelo comando `zyos-motion --remove` requer confirmação.

Os originais do usuário permanecem intactos. O diretório privado em `$XDG_DATA_HOME/zyos-motion` recebe um MP4 H.264 sem áudio, um JPEG e metadados por trecho. Em vez do limite anterior de 512 MiB de entrada, a reserva é o maior valor entre 10% do espaço livre e 128 MiB, com teto configurável pelo usuário. A conversão é local e assíncrona, não é disparada pelo bloqueio. Os processos de FFmpeg e FFprobe são limitados, recebem um descritor local e rodam em Bubblewrap sem rede. Não há queda automática para um conversor sem isolamento.

- O perfil Econômico limita a 720p e 15 FPS, o Equilibrado a 1080p e 30 FPS e o de Qualidade a 2160p e 60 FPS. A resolução e a taxa originais ainda limitam o resultado. A opção automática considera a memória, a pressão, a CPU, a presença do dispositivo gráfico e a bateria, sem pressupor um decodificador acelerado.
- Para Intel HD 4000, use Econômico em 720p e progrida somente depois de medir. Não há exigência de AVX2, HEVC ou Vulkan no conversor.
- O desktop acompanha o estado do bloqueio pelo D-Bus e consulta a pressão de memória no componente opcional. A intenção é suspender o vídeo com uma tarefa de tela cheia. Verificação multimonitor, jogos e recuperação após suspensão ainda exigem ensaio. Não há troca dinâmica de resolução do monitor ou do compositor.
- Os vídeos e imagens Black Horizon, Liquid Carbon, Crimson Eclipse, Golden Atmosphere e Silent Orbit foram criados com [camadas procedurais próprias](../scripts/motion-originals.py). Um loop dura oito segundos. Os dez arquivos somam 2.345.070 bytes antes da compressão da ISO.

## Evidências locais

A série de testes cobriu MP4, WebM, MKV, MOV, GIF e APNG em arquivos gerados, incluindo áudio removido, trecho além de cinco segundos, orientação vertical, ultrawide, arquivo esparso acima de 512 MiB, cancelamento e arquivos inválidos. Cada contêiner depende dos codecs disponíveis. WebP animado permanece sem suporte. A prévia dos antigos JPEGs foi verificada com Qt 6.8.2. As [capturas do editor](galeria/1.0.0/alpha7/) mostram o próprio diálogo Qt renderizado fora da tela. Os testes de superfície, galeria e importação são locais, independentes da instalação virtual.

## Candidata 1fa377d · teste local de retorno

[Quarenta retornos antes](evidencias/alpha7/6cffacc-returns.jsonl) e [depois](evidencias/alpha7/1fa377d-returns.jsonl) no mesmo tipo de processo isolado Qt 6.8.2, sem reinicializar a superfície entre ciclos, com Silent Orbit em 1280 × 800 e renderização por software. O [teste](../tests/next/measure_returns.py) exige reprodução, encerramento da transição e destruição do player a cada ciclo. O limite de crescimento do RSS é de 64 MiB do quinto até o último retorno.

| Revisão | Ciclo 5 | Ciclo 40 | Diferença |
|---|---:|---:|---:|
| 6cffacc | 196,3 MiB | 372,0 MiB | +175,7 MiB |
| 1fa377d | 148,8 MiB | 150,2 MiB | +1,4 MiB |

A versão anterior ainda passava o primeiro quadro pelo JavaScript a cada ativação. O mecanismo QML podia reter a imagem até a coleta de lixo, mesmo depois da destruição do reprodutor. A correção consulta em C++ apenas a validade do quadro do sink e devolve um booleano. O temporizador só consulta durante a partida e para quando há quadro válido. Não há coleta forçada no Plasma.

A extensão para 125 retornos, reproduzível com `--cycles 125`, registrou 485,6 MiB ao final e máximo amostrado de 539,9 MiB [antes](evidencias/alpha7/6cffacc-125.jsonl). [Depois](evidencias/alpha7/1fa377d-125.jsonl), terminou em 155,1 MiB e chegou a 155,2 MiB. As duas séries mantiveram oito threads e 12 descritores nas leituras após o retorno. Não houve novo processo entre retornos de uma mesma série.

### Reprodução em software após a correção

A [nova série](evidencias/alpha7/1fa377d-software.jsonl) usa a mesma saída 1280 × 720 e a mesma sonda da seção seguinte. A primeira consulta positiva à superfície tem granularidade de atualização da cena. A prova de 4K coincidiu com outro processo Qt durante parte do intervalo. Não compare diretamente o custo de CPU entre execuções.

| Fonte | CPU parada / ativa / depois (%) | RSS parado / ativo / depois (MiB) | Recebidos / convertidos | Pronto / descarga (ms) |
|---|---:|---:|---:|---:|
| 720p15 | 0.6 / 13.4 / 0.8 | 86.3 / 157.0 / 142.1 | 75 / 75 | 140 / 6 |
| 720p24 | 1.3 / 22.3 / 1.0 | 86.4 / 159.3 / 144.4 | 1440 / 1439 | 123 / 6 |
| 1080p30 | 1.1 / 52.4 / 0.6 | 91.0 / 206.3 / 164.7 | 240 / 240 | 228 / 6 |
| 1440p30 | 0.9 / 54.0 / 0.8 | 97.1 / 263.2 / 230.8 | 180 / 123 | 190 / 7 |
| 2160p60 | 1.0 / 150.8 / 1.3 | 115.0 / 458.0 / 386.9 | 420 / 102 | 520 / 11 |

## Reprodução por CPU · 6cffacc · Qt 6.8.2

[Teste](../tests/next/measure_motion.py) da superfície Qt Quick em software, fora da tela, saída 1280 × 720. Silent Orbit foi a fonte de 24 FPS. Nas demais linhas usou-se testsrc2 em H.264. Cada processo teve dois segundos em repouso e quatro de aquecimento após o primeiro quadro no sink. CPU de 100% equivale a um núcleo ocupado. RSS mede o processo completo, incluindo as bibliotecas. [Amostras brutas](evidencias/alpha7/motion-software.jsonl).

| Fonte | Janela (s) | CPU estático / ativo / depois (%) | RSS estático / ativo / depois (MiB) | Recebidos / convertidos | Primeiro quadro / descarga (ms) |
|---|---:|---:|---:|---:|---:|
| 720p15 | 5.0 | 0.9 / 14.6 / 1.0 | 97.6 / 174.8 / 160.0 | 75 / 75 | 116 / 7 |
| 720p24 | 60.001 | 1.0 / 20.8 / 0.9 | 99.1 / 179.4 / 164.5 | 1440 / 1440 | 250 / 6 |
| 1080p30 | 8.001 | 1.2 / 47.3 / 0.9 | 101.9 / 233.4 / 187.8 | 241 / 240 | 155 / 8 |
| 1440p30 | 6.01 | 0.6 / 59.0 / 0.9 | 108.1 / 307.4 / 275.0 | 180 / 137 | 176 / 6 |
| 2160p60 | 7.002 | 0.7 / 113.5 / 0.6 | 123.0 / 706.0 / 585.0 | 420 / 103 | 313 / 6 |

O backend em software converte o quadro mais recente disponível e limita a frequência em fontes grandes. Em 4K60, 317 dos 420 quadros recebidos ficaram sem conversão. Os 103 convertidos equivalem a 14,7 por segundo. O ensaio mede o trabalho da CPU no intervalo e não mede a apresentação final no monitor. Os limites de conversão não eliminam o custo da decodificação. Recomenda-se preparar uma cópia menor.

Com Silent Orbit, o RSS passou de 178,2 MiB após aquecimento a 179,4 MiB após mais um minuto. A CPU passou de 1,0% para 20,8% durante a execução e retornou a 0,9% após a descarga. O teste verificou a destruição do QMediaPlayer e mais três segundos sem player ativo. O processo reteve parte da memória. Não é uma medição de energia ou uma garantia de estabilidade indefinida.

## Trinta desbloqueios na mesma sessão Wayland · 6cffacc

[Tempos individuais e contadores do processo](evidencias/alpha7/52290674259-motion.md) · [Vídeo do retorno](galeria/1.0.0/alpha7/bios-transition.mp4) · [Tela de bloqueio](galeria/1.0.0/alpha7/bios-locked.png) · [Quadro de repouso](galeria/1.0.0/alpha7/bios-settled.png)

No ensaio de 30 bloqueios consecutivos em BIOS e KVM, a senha errada manteve o bloqueio e a autenticação correta devolveu o mesmo Plasma em todos os ciclos. O tempo observado entre Enter e a confirmação do desbloqueio ficou entre 312 e 496 ms. Mediana de 443,5 ms, p95 de 482 ms. O medidor consulta a sessão aproximadamente a cada 100 ms. A verificação inclui a saída do PID do greeter. A amostra de 882 ms do bloqueio automático em outra execução excedeu a meta de 800 ms. São cenários e executores diferentes.

A mediana de RSS do bloqueador foi de 393.140 KiB. A mediana do custo de CPU durante um segundo de bloqueio foi de 168 ticks de processo. O RSS do Plasma passou de 562.484 para 665.136 KiB (+100,2 MiB) entre os ciclos 1 e 30. De 26 a 30, subiu 1.108 KiB. É preciso acompanhar retenção e caches antes de concluir que o custo se estabilizou. O custo de reprodução em software é relevante para processadores de dois núcleos.

O [ensaio complementar](evidencias/alpha7/52291391561-recovery.txt) confirmou alternância de quadros na área de trabalho em modo Contínuo antes e depois da troca real do modo de vídeo VirtIO de 1280 × 800 para 1024 × 768. A sonda compara a cor dominante dos quadros de uma mídia de laboratório. O vídeo publicado mostra o cenário próprio Silent Orbit. A captura começa com a sessão desbloqueada e sem o processo de autenticação.
