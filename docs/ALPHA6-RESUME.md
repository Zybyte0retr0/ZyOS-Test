# Retomada Alpha 6

## Fechamento da candidata f641718

[Resultado consolidado](ALPHA6-FINAL.md). O último push de laboratório foi 0e2c759. A galeria mais recente é f9d451c. Nenhuma nova ISO foi necessária. Em 52178586568 passaram 25 boots por disco, incluindo 20 ciclos extras. Em 52181309082 a auditoria dos logs confirmou as duas sequências, inclusive os tempos de cada ciclo que excediam o limite de 4.096 bytes das anotações. Os dados estão em docs/evidencias/alpha6. As oito sessões de 52179925038 foram confirmadas com os dois marcadores de saída e as medições recuperadas. Não há workflows de QA desta rodada em aberto.

Para conferir o ponto publicado use `git log -1 --oneline`, `git ls-remote origin refs/heads/engineering/alpha6-stability` e `gh run view 52181309082`. Próximo ponto técnico em equipamento disponível e autorizado, seguindo [a matriz de hardware](HARDWARE-COMPATIBILITY.md). Comece pela tecla AB11 em teclado físico e pelo renderizador do KWin. Sem gravação em disco físico nesta rodada. Mantenha aberta a ressalva da legenda de particionamento na área protegida do instalador.

## Histórico de retomadas

Branch exclusiva `engineering/alpha6-stability`. Checkpoint remoto 71d5fc5, galeria d284094 integrada sem descarte. Recuperados tests/response, tests/next/files.py, workflow e SESSION-PERFORMANCE.md. Install Resume em aa930a9, vídeo em 64e4882. Hardware e identidade em 588722c e 4a36df1.

Execução 51953136742, fonte 65f1c20. Quatro boots Live e galeria aprovados. Artefato 17914781594, 1.955.706.880 bytes, SHA-256 b0bf4c0d89886fc95bc5ccad89c466f2bb3d7c144435cb4014d89b1be9e79fc6. BIOS e UEFI interrompidos em truncate ram.img com Permission denied antes de iniciar a VM. O cp repassava o modo de leitura da mídia. tests/install/prepare-ram cria cópia exclusiva 0600 em pasta 0700 do executor. Verificar com `bash tests/install/test_ram`. Repetir só laboratório com `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=51953136742`. Essa imagem histórica permite testar o laboratório. O ajuste posterior de prévia do vídeo exige nova candidata.

Files6 retoma as medições. Perf6 verifica resposta gráfica. QA6 revisa o piloto e o GRUB. Integração e CI ficam com o coordenador.

Em 344b8f7 passou a regressão 0444 → 0600 e os sete testes do piloto. Execução 52157615965 reutiliza o artefato 17914781594 na matriz de instalação. O download completo de logs por gh encontra restrição no host de resultados. Consultar os eventos públicos em `gh api repos/Zybyte0retr0/ZyOS-Test/check-runs/ID_DO_JOB/annotations --jq '.[].message'`.

Próxima candidata incorpora o ajuste da prévia, captura de desktop antes do terminal e condição de primeira sessão. Files6 concluiu o ensaio com 50 mil itens. QA6 passou nos seis testes de contrato sem discos. Perf6 compilou o ping X11 e testa quadros renderizados com resposta a mensagem. Os resultados integrados dependem das execuções de instalação e response.

A nova imagem é construída em [52158154964](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964) a partir de f641718. Para a rodada prolongada, use `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f cycles=20` depois de a matriz curta passar. O teste adicional usa apenas discos virtuais novos e o mesmo hash da imagem.

## Recuperação em 27/12

O remoto 8a8970d inclui 19ecff9. A fonte distribuída permanece f641718. A execução 52158154964 aprovou os quatro boots Live e a galeria. O artefato live-f64171848e7e411345e66fdefb6aa3472c856c78 (17995048265) contém a ISO de 1.955.690.496 bytes, SHA-256 3fd22071fbb33a70c4176e75e74f600ea23847efb4ad43d23e1a52f4fe57e862, disponível até 03/01/2027 19:24 UTC segundo o GitHub.

Calamares concluiu BIOS e UEFI. A primeira partida independente e a segunda VM do benchmark pararam no acesso a /dev/kvm. A nova sonda verifica o dispositivo e a aceleração a cada processo. Também foram corrigidos a máscara de eventos Qt no ensaio e o controle de concorrência da galeria. Rodar `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=all`. Aguardar aprovação de ambas as instalações antes de cycles=20.

## Estabilização após 52163127798

Remoto recuperado em a87c5f5. As fontes da ISO f641718 continuam idênticas. O manifesto e o hash independente passaram nas três VMs. O boot do disco, a persistência e a instalação ocorreram em BIOS e UEFI. BIOS chegou ao quinto boot e à tela SDDM, mas a asserção da sessão falhou. UEFI carregou o kernel anterior 6.12.121 e parou no pipeline de efibootmgr com 141. A sonda KVM abriu o dispositivo e o QEMU recebeu EACCES. Sem comparação válida nessa rodada.

Checkpoint fa3dfaf enviado. A regressão do consumidor que encerra a leitura cedo reproduziu PIPESTATUS 141 0. A correção testa a leitura completa, partição, UUID, nome, caminho e arquivos EFI. Seis casos locais passaram. Para a comparação, conferir o grupo kvm no executor e consultar as anotações ZYACCEL. Comandos de retomada na branch de engenharia, sempre com a mesma imagem:

```sh
gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=response
gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=install
```

1a9b6a4 está no remoto. Comparação KVM em [52177210156](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52177210156). A nova matriz curta usa interação reversível com o campo de senha, confirmação das etapas SDDM e Wayland, ciclo estático, vídeo e persistência do widget no mesmo disco. Foram aprovados localmente 12 testes do controlador e seis da validação EFI. Consultar as anotações dos jobs antes da rodada de 20 ciclos.

Em 59aced1 começou 52177349319. A sonda de 52177210156 revelou ausência de permissão individual logo após o ioctl. A troca de grupo com sudo -g não ocorreu. O runner e o QEMU continuaram com UID 1001 e GID 1001, o dispositivo manteve inode 627 e GID 993. A nova tentativa usa associação padrão do usuário runner ao grupo kvm no executor descartável, com verificação do GID e UID antes de iniciar o processo. Nenhuma mudança na ISO.

**Último marco de execução** · 5490c66 enviado. A [matriz 52177432676](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52177432676) utiliza a ISO de 52158154964 e inclui as três correções. Solicitei cancelamento da tentativa redundante 52177349319 antes de repetir a parte demorada com o grupo anterior. Verifique os jobs 161346710011, 161346710332 e 161346710423 em `gh run view 52177432676`. Se o download de logs estiver indisponível, consulte as anotações por ID. Para comparação separada em emulação, somente se necessária, use `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=response -f bench_tcg=true`. Condicione a execução prolongada à aprovação dos dois jobs de instalação.

## Matriz curta aprovada nos dois firmwares

Em 5490c66, os jobs 161346710011 e 161346710332 de 52177432676 concluíram seis boots cada em KVM com login, bloqueio estático, desbloqueio, vídeo, persistência e remoção do relógio. Galeria 60532d4. Medições em docs/evidencias/alpha6/52177432676-{bios,uefi}.md. O benchmark separado falhou somente nas amostras de menu. Corrigir a sonda visual e repetir a comparação. Os inputs reuse, suite e cycles foram conferidos. O próximo comando é `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=install -f cycles=20`.

**Ensaio prolongado** · ac150f9 enviado e em teste na [execução 52178586568](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178586568). A comparação anterior teve onze respostas das sete aplicações em cada versão e nenhuma medição válida de Alt+F1. A nova sonda cria uma janela cinza temporária após medir os clientes, confere a cobertura no framebuffer e conserva as exigências de abertura e fechamento. Apenas no convidado de QA. Repetir somente a comparação com `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=response`.

**Prova das janelas instaladas** · a8206b4 enviado, comparação em [52178842432](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178842432) e resistência em 52178586568. A verificação de existência e o teste gráfico Live são complementados por uma abertura de cada lançador na sessão instalada. A sonda reutiliza o ping EWMH do ensaio Live. Os 13 testes do controlador, seis de EFI e o teste de RAM passaram localmente. Executar a matriz curta adicional com `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=install` e exigir os quatro marcadores window-ok em ambos os firmwares. Nenhum novo build.

**Auditoria dos logs** · a8628dc enviado. As janelas em disco são verificadas em 52178999491. O download de artefatos pelo cliente desta estação retornou HTTP 403. A etapa audit do próprio Actions lê somente os logs dos dois jobs aprovados e confere em separado a sequência e os identificadores dos boots, os eventos de sessão e o acelerador real do QEMU instalado. Rodar `gh workflow run linux.yml --ref engineering/alpha6-stability -f audit=52177432676` e, após o término do ensaio prolongado, `gh workflow run linux.yml --ref engineering/alpha6-stability -f audit=52178586568 -f cycles=20`. A auditoria não baixa a ISO nem inicia VMs.

**Sessões com senha** · d679a95 enviado. [Auditoria 52179183001](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52179183001) confirmou os dois discos em KVM, seis boots e duas sessões gráficas por firmware. A comparação instalada usa o mesmo piloto do SDDM, com expectativa específica do erro de tradução somente para a Alpha 5 de hash fixado. Comando da comparação `gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=sessions`. Quatro sessões por disco BIOS sem manutenção. Não substitui o ensaio de instalação completa com manutenção.

**Continuidade** · 8cc42b4 enviado e em teste em 52179430526. A suíte local de 14 testes do controlador inclui rejeição de identificadores repetidos e desbloqueio ausente. Consulte `gh run view 52179430526`, `gh run view 52178842432`, `gh run view 52178999491` e `gh run view 52178586568`. A auditoria da sequência curta passou em 52179183001. Os históricos abaixo dos resultados atuais nos relatórios referem-se a testes anteriores.

**Comparação instalada descartada** · 6cd7f91 enviado. Embora o Actions 52179430526 indicasse sucesso, a anotação do job mostrou LAB ERROR guest line 13 na Alpha 5. Essa imagem não contém o catálogo pt_BR externo da Alpha 6. A referência exige o texto conhecido no próprio resumo. A candidata mantém as duas exigências originais. O step passa a usar bash com pipefail e exige os dois marcadores de conclusão. Retomar somente suite=sessions, reuse=52158154964.

**Medições Live e janelas** · dc2a400 enviado, galeria automática f9d451c integrada por avanço rápido. A comparação Live 52178842432 passou, 176 medições de primeira abertura e reabertura verificadas. As duas instalações de 52178999491 abriram e confirmaram as quatro janelas. Fontes da ISO seguem idênticas. Consultar `gh run view 52179925038` para as sessões instaladas e `gh run view 52178586568` para a resistência. Auditar os registros depois da conclusão dos dois jobs de resistência.

**Resistência em UEFI** · 639bfc3 enviado. O job 161350389832 confirmou 25 boots, 20 ciclos e saída zero. A anotação do job foi truncada pelo GitHub em 4.096 bytes. A auditoria dos dois arquivos lab.log emitirá as medições em lotes de dez, sem credenciais. Iniciar após a conclusão da BIOS com `gh workflow run linux.yml --ref engineering/alpha6-stability -f audit=52178586568 -f cycles=20`.
