# ZyOS 1.0.0 Alpha 7 · continuidade

Base remota confirmada em 51a63f9 na engineering/alpha6-stability. Main ad90d15. A nova branch engineering/alpha7-motion-performance mantém os dados de referência em docs/evidencias/alpha6 e os [resultados anteriores](ALPHA6-FINAL.md). Antes de editar, make theme-check comprovou 205 arquivos protegidos e 83 gerados. Sem KVM local. Usar Actions para instalação em discos descartáveis.

Próximo passo após a fundação é integrar a importação e o editor ao plugin Plasma, preservando as configurações anteriores. Para conferir o ponto enviado, use git log -5 --oneline e git ls-remote origin refs/heads/engineering/alpha7-motion-performance. A versão da ISO será conferida no fluxo linux.yml.

## Foundation 7205790 enviado

O anexo reenviado é idêntico ao primeiro, SHA-256 82099bef312633533cc173f999ab82424d05af504c6e274d36dfc221d085a9a2. Frentes import7, editor7 e hardware7 retomadas. Integração, reprodução, laboratório e publicação são coordenados na branch nova. Cinco cenários próprios são gerados em scripts/motion-originals.py e distribuídos com cartazes estáticos. A importação JPEG da Alpha 6 continua disponível ao laboratório. A regra de legibilidade do instalador atua apenas na legenda de partições durante a configuração da imagem. Confirmar na captura real.

## Mídia e diagnóstico

7a32d65 enviado. O backend local usa ffprobe/ffmpeg isolados e mantém a mídia original intacta. Oito testes reais de mídia passaram (inclusive 4K curto e 513 MiB esparsos). Sem WebP animado. Doctor tem novos diagnósticos de energia, Motion e vídeo, com 14 testes locais aprovados. Próxima etapa é validar o plugin com o editor e o KScreenLocker sem mudar autenticação. Nenhum hardware físico testado.

## Integração nativa

f4d4136 enviado. Seis testes do editor e três da superfície passaram com Qt 6.8.2 em software. O primeiro ensaio deixou o quadro parado com VideoOutput. A classe RasterVideo do plugin org.cezbyte.motion resolveu isso sem ativar serviço permanente. O controlador de sessão apenas observa org.freedesktop.ScreenSaver. Não recebe senhas nem altera autenticação. Oito testes antigos de personalização tiveram sete sucessos e uma prévia PyQt6 não disponível. O teste novo usa PySide6. Capturas reais do editor offscreen em docs/galeria/1.0.0/alpha7. Próxima etapa é compilar a ISO no Actions e testar a configuração no Plasma.

## Preparação do build

8bd9388 enviado. Fluxo linux.yml adaptado à branch Alpha 7. A imagem da Alpha 6 vem do artefato 17995048265 com hash verificado. Comando de consulta após push: gh run list -w linux.yml -b engineering/alpha7-motion-performance. Aguardar live e instalações curtas antes do teste de resistência.

## Construção 9e98d62

Push confirmado na branch engineering/alpha7-motion-performance. [Actions 52208520829](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52208520829) iniciou a geração da ISO. Testes locais do controlador (14), galeria, manifesto e arquivos gerados aprovados. Consultar gh run view 52208520829. Se live passar, reutilizar com -f reuse=52208520829 nas próximas medições. Não repetir o build por alterações de testes ou relatórios.

## Ensaio específico de bloqueio

7764104 enviado. 15 testes do protocolo e o ensaio local de concorrência da galeria passaram. A suíte motion cria uma conta de laboratório numa instalação nova, confirma 30 ciclos na mesma sessão e verifica a recusa de uma senha incorreta. Registra os tempos e a memória, e filma o retorno ao desktop vazio somente depois da confirmação de desbloqueio e término do greeter. Após o sucesso de live, executar gh workflow run linux.yml --ref engineering/alpha7-motion-performance -f reuse=52208520829 -f suite=motion e repetir com suite=sessions para comparar as instalações. Não confundir a rodada de bloqueios com as reinicializações por firmware.

## Correção do consumo progressivo

a640f8c enviado. Cancelei 52208520829 antes da distribuição. O processo de teste em software cresceu de aproximadamente 180 MiB para cerca de 7 GiB num minuto com um observador QML permanente de QVideoFrame. A conexão JS foi limitada ao primeiro quadro. Na repetição com o mesmo vídeo Silent Orbit a 720p24, a memória residente ficou em 177,9 MiB após aquecimento e 179,5 MiB após 60 segundos adicionais. A sonda registrou 1.440 quadros no sink e zero após a descarga. A contagem da primeira sonda era incompleta porque observava os filhos de QVideoSink. A medição corrigida consulta o sink do player. Isto exige uma nova ISO. Não reutilizar o ID cancelado.

## Candidata corrigida 9fca949

Commit e push confirmados. Build [52209266912](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52209266912), job live 161449050666. Substitui a tentativa cancelada. Todos os 79 testes Python passaram no ambiente local, incluindo a prévia legada com PyQt6 e os testes novos com PySide6. Após a conclusão de live, usar -f reuse=52209266912 para as opções de suite motion, sessions e install. Somente usar cycles=20 quando as duas instalações curtas estiverem aprovadas.

## Correção da fila em 2160p

720efd2 enviado. O caso de 2160p60 em software revelou crescimento da fila de conversão. Cancelei 52209266912. Com a versão intermediária da correção, o processo encerrou a reprodução em 7 ms em vez dos 7.086 ms observados antes. O novo plugin reúne pedidos pendentes e só lê o quadro mais recente. Ele limita a frequência de conversão em software para fontes acima de 1080p e mede entregas e conversões separadamente. A comparação da candidata usará a nova execução. As duas tentativas canceladas não disponibilizam ISO para uso.

## Retomada · candidata 6cffacc e galeria 48c751f no GitHub

[Build 52209736953](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52209736953) aprovado, inclusive comparação Live e os seis boots instalados por firmware. [Artefato 18016910394](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52209736953/artifacts/18016910394), [hash da ISO](evidencias/alpha7/SHA256SUMS.txt), [medidas em software](evidencias/alpha7/motion-software.jsonl), [relatório](TEST-REPORT.md) e [desempenho](PERFORMANCE-REPORT.md). Todos os 79 testes locais aprovados. A captura do Calamares confirma os nomes legíveis. A capacidade em cinza ainda tem contraste limitado.

Acompanhar com gh run view nos IDs 52289438690 (20 ciclos por firmware), 52289446564 (30 bloqueios) e 52289500348 (sessões instaladas). 52289442683 foi ignorado pelo filtro de ciclos e substituído pelo ensaio de sessões sem ciclos extras. Se a rodada prolongada passar, executar gh workflow run linux.yml --ref engineering/alpha7-motion-performance -f audit=52289438690 -f cycles=20 e conferir os dois logs. Usar git fetch origin refs/heads/engineering/alpha7-motion-performance e git merge --ff-only FETCH_HEAD para sincronizar a galeria antes de novos commits. Não refazer a ISO para atualizar documentação ou laboratório.

## Recuperação e empacotamento

e8a824d e 0af87a3 enviados. Verificar 52289961554 (bloqueio automático após inatividade, cópia com defeito e removida, widget em VM descartável) e 52289999448 (segunda amostragem independente do desempenho após o aumento de 52 ms na mediana do Chromium). O controlador passou em 16 testes. A superfície passou em cinco, incluindo falha real do decoder com retorno a vídeo válido, redimensionamento, troca de mídia e ativação interrompida. Após fechar ALPHA7-FINAL.md, executar gh workflow run linux.yml --ref engineering/alpha7-motion-performance -f reuse=52209736953 -f suite=package. Esse escopo confere a ancestralidade, a integridade dos artefatos, os quatro boots, as fontes da imagem e o hash publicado antes de redistribuir a ISO original com os relatórios.

## Verificações adicionais · d5611ef enviado

- 52289446564 completou 15 ciclos e interrompeu o 16º após desbloqueio na asserção conjunta do PID do greeter e da identidade do Plasma. Não há base para atribuir a falha a um deles. A galeria parcial 5f31e91 mostrou a próxima tela de bloqueio na captura de repouso. 52290585673 foi cancelado para incluir o ajuste da janela de gravação. Verificar 52290674259 e comparar os quadros de bios-transition.mp4. O teste aguarda a saída do mesmo PID dentro do limite original e mantém a exigência do mesmo Plasma.
- 52289961554 aprovado. O bloqueio automático e a recuperação com cópia corrompida e removida passaram. A galeria dessa execução não sobrescreveu uma galeria concorrente. A captura uefi-desktop.png já mostra o widget do ensaio de persistência.
- 52290443229 aprovado. Sonda de processos e caches em partida separada de cada versão. Os dados estão em docs/evidencias/alpha7. As fontes da ISO não mudaram. Nova suíte local completa aprovada com 82 testes e conferência do Black Glass.
- Relatório ALPHA7-FINAL.md iniciado. Faltam os resultados das sessões pareadas, da segunda comparação Live, dos 30 bloqueios e dos 40 ciclos, a auditoria dos logs e o pacote final. Usar gh run view para acompanhar cada ID e verificar a galeria antes do pacote.

## Sessões e duas rodadas Live · 7e6c0d0 enviado

52289500348 e 52289999448 passaram. A comparação instalada confirmou quatro sessões em cada Alpha. A repetição do desempenho corroborou maior tempo de reabertura do Chromium nas duas rodadas. Conferir a ordem invertida e os pacotes em 52291781078. O piloto de instalação em 0cfd4b5 passou a exigir uma única instância dentro de Calamares devido a um timeout auxiliar durante as instalações pareadas. 52291391561 testa a correção junto com a troca de resolução em modo contínuo. Conferir também 52290674259 e 52289438690. As tabelas de eventos e tempos estão em docs/evidencias/alpha7.

## 30 ciclos e duas resoluções · galeria 200abf7 recebida

52290674259 aprovado com trinta confirmações da mesma sessão e recusa da credencial incorreta. Capturas da tela bloqueada, do retorno, do cartaz, do editor, do controle de energia e do painel de bloqueio verificadas. O vídeo do segundo ciclo tem 38 amostras de QMP e não inclui entrada de credenciais. 52291391561 aprovado, com a nova restrição de Calamares e vídeo verificado em 1280 × 800 e 1024 × 768. As duas instalações de 52289438690 terminaram com sucesso. Conferir a auditoria e fechar o pacote da candidata de 6cffacc.

## Auditoria 52292495627 e correção de retenção entre retornos

A auditoria passou 25 boots distintos, 21 sessões e 20 ciclos de resistência em cada firmware da imagem 6cffacc. 52291781078 confirmou que a ordem interfere na diferença do Chromium. Em 40 retornos cinematográficos sem reiniciar o processo, a superfície isolada aumentou de 146,1 a 372 MiB, mesmo sem sobrar QMediaPlayer. Um ensaio com coleta de lixo do QML liberou a memória. Para impedir o acúmulo, o novo plugin consulta a validade do primeiro quadro em C++ durante a partida, sem passar QVideoFrame ao JS. Não força GC na sessão. Os cinco testes da superfície passaram. Esta alteração do binário exige nova candidata. Preservar a série anterior com o identificador 6cffacc e substituir o hash principal somente após conferir a nova imagem.

## Candidata 1fa377d · correção por ciclo

Push confirmado e [compilação 52292963088](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088) iniciada. Apenas linux/motion/session.cpp e Stream.qml mudaram nas fontes da imagem em relação a 6cffacc. Com o novo teste, a memória no 40º retorno caiu de 372 para 150,2 MiB no processo isolado em software. Cinco testes de superfície aprovados. Aguardar live. O monitor local /workspace/final7-auto registra os escopos enviados em /workspace/final7-auto.log. Não repetir envios. Após live, ele aciona a recuperação, aguarda as instalações e a galeria, pede 20 ciclos e 30 bloqueios e audita os logs após os 20 ciclos. Conferir o andamento com gh run list -w linux.yml -b engineering/alpha7-motion-performance. Atualizar SHA256SUMS.txt e as tabelas com a validação de 1fa377d antes do pacote final com reuse=52292963088 e suite=package. A série 6cffacc foi preservada.

## Live 1fa377d aprovado

[Artefato 18047789673](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088/artifacts/18047789673) de 1.958.705.152 bytes para a ISO, disponível até 04/01/2027 às 12h27 UTC. O [manifesto](evidencias/alpha7/SHA256SUMS.txt) aponta para a revisão atualizada. Os quatro boots Live passaram. As instalações estão na mesma execução 52292963088 e a recuperação em 52294909100. Acompanhar as etapas encadeadas em /workspace/final7-auto.log. Não iniciar outro build. Os dados de 125 retornos e os cinco limites de conversão foram publicados em f01d244.

## Instalações e comparação Live da imagem corrigida

52292963088 integralmente aprovada, galeria c579a9a sincronizada. Seis boots por firmware na matriz curta e 176 lançamentos registrados. [Recuperação 52294909100](evidencias/alpha7/52294909100-recovery.txt) aprovada inclusive após a troca de resolução. Próximos resultados são 52296453142 (20 reinícios por firmware) e 52296473653 (30 bloqueios). Aguardar a auditoria automática de 52296453142. Os relatórios no pacote deverão identificar 1fa377d como fonte da imagem. O SHA-256 foi reconferido nos quatro jobs e na recuperação.

## Incidente de estabilidade · 52296473653

O ensaio de trinta bloqueios em 1fa377d falhou no quarto retorno, com mudança de PID do Plasma. A terceira amostra já estava sem valor de RSS. Não tratar a aprovação do ciclo da imagem anterior como prova da nova imagem. 74cc53d reforçou o teste para exigir memória válida nas duas fases e classificar erros com marcadores restritos. Repetição com diagnóstico em 52297957673. O build da ISO não mudou. Não substituir o histórico do incidente se o próximo ensaio passar. A prova estendida de instalação continua separadamente em 52296453142.
