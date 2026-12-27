# Sessão e desbloqueio

O caminho de autenticação continua em SDDM, PAM, KWallet e KScreenLocker. A conta Live é temporária e sem senha. Testes de desbloqueio protegido exigem instalação. Não configure autologin para medir login.

A atualização dos caches globais acontece na construção. Os nomes nativos usam as mesmas entradas do KDE e não introduzem processos residentes. A compilação adaptativa é acionada pelo usuário. O vídeo opcional fica desligado por padrão. O Doctor só coleta indicadores quando solicitado.

## Protocolo

Em cada imagem use o mesmo disco virtual, CPU, memória, saída gráfica e idioma. Cronometre separadamente do início da VM até o SDDM, do envio da senha até o primeiro comando aceito e do envio de senha no bloqueio até a resposta da sessão já aberta. Faça 20 repetições, registre mediana, p95 e falhas. Não inclua tempo de digitação. Confira `systemd-analyze --user critical-chain`, `systemctl --user --failed` e `zyos doctor --session --performance`. Nunca registre a senha, as teclas ou o conteúdo de janelas particulares.

Em Review, o terminal é medido até criar um marcador no diretório temporário, e o Chromium até o DOM local com JavaScript em processo headless. Há uma captura separada do Chromium gráfico. As janelas já abertas e caches podem afetar as medidas. Não extrapole os tempos para notebooks ou para uma primeira execução a frio.

## Ensaio pareado entre versões

O job response faz cinco partidas de cada versão no mesmo executor KVM, em ordem alternada. As duas ISOs passam por SHA-256. São 2 vCPUs, 4 GiB, vídeo virtio sem aceleração 3D, sem rede ou disco persistente. A injeção do piloto em RAM usa kernel e initramfs extraídos da respectiva imagem. O instante zero precede o QEMU, mas a carga é direta, sem o menu da mídia. A amostra PANEL exige resposta do Plasma com o painel carregado. O autologin Live não mede SDDM com senha. A leitura de RAM é MemTotal menos MemAvailable. A CPU inclui o trabalho residual depois de 12 s de espera, em uma janela de cinco segundos.

Na primeira partida, o piloto executa uma abertura inicial e dez reaberturas por aplicativo. Usa XWayland na sessão Plasma para consultar de forma idêntica as duas versões. Aguarda uma janela normal visível com o PID exato e resposta do loop de eventos ao protocolo _NET_WM_PING. Não mede carregamento de páginas, todos os plugins, nem a versão Wayland nativa dos clientes. Uma série incompleta indica erro, PID delegado ou protocolo ausente. É inválido substituir tempos ausentes por zero. O teste mantém Chromium com sandbox e perfil descartável. Reproduza com `bash tests/response/run` após conferir a ISO candidata em out/next, tendo gh autenticado para leitura da Alpha 5, gcc, libx11-dev, xorriso, cpio e QEMU com KVM.

## Trabalho evitado a partir do segundo login

O gerador XDG do systemd em Debian 13 confirmou a unidade de boas-vindas app-zyos\\x2dwelcome@autostart.service. O programa importava o PySide6 antes de perceber que o marcador da primeira sessão já havia sido consumido. Uma condição de existência em %E/zyos/primeira-sessao agora antecipa a verificação nessa unidade. A abertura manual e o primeiro login conservam o programa original.

Em uma conta temporária sem marcador no contêiner Debian, o comando original --first durou 605,93 ms na primeira chamada e 249,34 ms de mediana em dez chamadas seguintes, entre 197,54 e 466,67 ms. A verificação externa com test -e teve mediana de 2,58 ms. Esse controle mede o custo isolado de um processo dispensável. A condição executada pelo próprio systemd e o ganho no caminho crítico do login exigem medição separada.
