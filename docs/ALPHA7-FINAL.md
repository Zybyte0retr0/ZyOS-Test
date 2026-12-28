# ZyOS 1.0.0 Alpha 7 · CEZBYTE

Candidata experimental da branch `engineering/alpha7-motion-performance`. A distribuição é pelo GitHub Actions. A main continua em ad90d15, a Alpha 6 em 51a63f9 e a tag da Alpha 5 em 42fa648. Não houve merge, publicação estável ou gravação em equipamento físico.

## Imagem e reprodução dos resultados

- [Compilação e matriz inicial](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088) da revisão `1fa377d79dc824c77be8327d703b6a56794f4620`. O artefato original foi gerado antes dos relatórios finais.
- `ZyOS-1.0.0-alpha.7-x86_64.iso` com 1.958.705.152 bytes. A [Alpha 6](ALPHA6-FINAL.md) tinha 1.955.690.496 bytes. A diferença de 3.014.656 bytes representa 0,15%. Não é necessário juntar partes.
- [SHA-256 da ISO](evidencias/alpha7/SHA256SUMS.txt) `11773dd7f7c80f3b7d668a591eb056539b16bb46f915cac1e701d002520cd885`.
- Extraia primeiro o ZIP. Compare `Get-FileHash .\ZyOS-1.0.0-alpha.7-x86_64.iso -Algorithm SHA256` no PowerShell ou execute `sha256sum -c ISO-SHA256.txt` no diretório extraído. O hash identifica a imagem testada, sem assinatura digital. Prefira o modo Live numa VM x86-64 descartável com 2 vCPUs, 4 GiB e vídeo VirtIO. Para instalar na VM, destine um disco virtual vazio de 32 GiB. Essa é uma configuração de ensaio. O modo DD do Rufus corresponde à cópia raw da ISO híbrida e apaga a unidade de destino. Não houve ensaio com pendrive físico.

## O que mudou

Acesse **Configurações do Sistema → Bloqueio de tela → Aparência → ZyOS Motion Wallpaper → Galeria e editor**. Escolha um dos cinco originais ou importe um vídeo local. Ajuste trecho, resolução, taxa de quadros e quadro de repouso. Prepare a prévia, confirme a seleção e aplique no KDE. Para animar a área de trabalho, escolha o plugin também no desktop. Use o mesmo vídeo nas duas superfícies e selecione **Cinematográfico** no desktop para o retorno com desaceleração. **Contínuo** ativa a reprodução no desktop. O tema padrão continua estático. [Guia completo e custos da reprodução](MOTION-REPORT.md).

A conversão gera uma cópia privada sem áudio. Um erro de reprodução não muda o mecanismo de autenticação. A tela de login SDDM permanece estática. O bloqueio usa o relógio e os controles nativos. A transição reproduz um trecho breve e volta ao quadro escolhido, sem sincronização exata com o último quadro do bloqueio.

## Comparação no mesmo executor

A [matriz inicial](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52292963088) da candidata final passou em BIOS e UEFI com CD e USB, instalação, retorno aos dois discos sem ISO e comparação Live. As metas são referenciais. Os valores absolutos variam entre executores. [Tempos individuais](evidencias/alpha7/52292963088-response.md).

| Live com Motion desativado | Alpha 6 | Alpha 7 corrigida | Meta |
|---|---:|---:|---:|
| Painel | 15,916 s | 15,865 s | 13 s |
| RAM em repouso | 1065 MiB | 1068 MiB | 1050 MiB |
| Menu | 146 ms | 148,5 ms | 130 ms |
| Zynsole | 344,5 ms | 336,5 ms | 280 ms |
| ZyScript | 393,5 ms | 389,5 ms | 320 ms |
| Zyrchives | 462 ms | 456 ms | 370 ms |
| Chromium | 692,5 ms | 701 ms | — |

Nessa rodada, as duas versões excederam todas as metas Live acima. O painel adiantou 51 ms e o uso de memória do sistema, medido por MemTotal menos MemAvailable, variou 3 MiB. Os tempos de aplicativo representam medianas de reaberturas. Os testes com ordem invertida e os detalhes das rodadas anteriores estão no [relatório](PERFORMANCE-REPORT.md). Não há evidência de uma melhora geral de velocidade.

## Implementação e evidências

| Revisão | Entrega |
|---|---|
| 7205790, 7a32d65 | Fundação, legibilidade do instalador e cinco paisagens da CEZBYTE |
| f4d4136, 8bd9388 | Importação isolada, Doctor, editor, galeria, plugin Qt e superfícies do Plasma |
| 9e98d62, a640f8c, 720efd2 | Construção, comparação entre versões, ensaio da sessão e capturas |
| 9fca949, 6cffacc | Observação do primeiro quadro e limite de conversão por CPU |
| 0af87a3, f58b10e, 9ee9b33 | Recuperação, pacote de relatórios, sonda de processos e caches |
| 9bc5aec, d5611ef | Separação da saída do greeter e do Plasma e janela de captura do segundo ciclo |

Veja a [galeria](galeria/1.0.0/alpha7/), o [relatório de testes](TEST-REPORT.md), as [medições comparativas](PERFORMANCE-REPORT.md) e o [registro de continuidade](ALPHA7-RESUME.md). As quatro capturas de importação, galeria, trecho e prévia vêm do diálogo Qt em modo offscreen. As capturas de sessão vêm da tela da VM.

As únicas mudanças em componentes da imagem após 6cffacc foram a consulta nativa de quadro disponível em `linux/motion/session.cpp` e seu uso em `Stream.qml` (1fa377d). O ensaio isolado de 125 retornos terminou em 155,1 MiB de RSS, frente a 485,6 MiB antes. Os testes de ciclo e de ordem de lançamento estão nos commits 7d32099, 9df7ef9, f01d244 e 7e6c0d0. A revisão 0cfd4b5 restringe o piloto ao instalador e verifica mudança de resolução na VM.

## Limites da candidata

- Sistema e aplicativos avaliados em VM. [Samsung e Dell com HD 4000](HARDWARE-COMPATIBILITY.md), teclado ABNT2 físico, suspensão, saída de vídeo externa, troca de monitor, DPMS, jogos e autonomia na bateria ainda precisam de equipamento real.
- Aceleração e apresentação dos quadros no monitor não foram medidas. O perfil de qualidade aceita 4K60 na preparação. Em software, a amostra 4K atingiu cerca de 14,6 conversões por segundo. Para máquinas antigas, comece por 720p15.
- Sem WebP animado, reprodução reversa ou redução dinâmica de resolução durante a execução. O modo Desempenho e o de Continuidade usam o quadro estático. O editor não altera o vídeo original.
- O resumo de particionamento voltou a mostrar os nomes das partições com contraste. Os números de capacidade em cinza continuam discretos. [Limitações e riscos conhecidos](KNOWN-ISSUES.md).
