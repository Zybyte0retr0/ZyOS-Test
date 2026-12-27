# Estado da candidata Alpha 6

**[Fechamento técnico](ALPHA6-FINAL.md)** · Passaram os 40 ciclos de resistência em KVM e a comparação com login por senha em instalações limpas. O relatório separa as regressões de desempenho e os ensaios físicos pendentes.

A candidata f641718 passou nos quatro boots Live, nas duas instalações completas e no teste das quatro janelas por firmware. A medição Live com menu completo passou em 52178842432. Consulte o [relatório de testes](TEST-REPORT.md), a [comparação](PERFORMANCE-REPORT.md) e os [checkpoints](ALPHA6-RESUME.md). As seções seguintes registram a evolução dos diagnósticos.

A matriz 52177432676 de 5490c66 substitui as tentativas de diagnóstico anteriores. Leia [a retomada](ALPHA6-RESUME.md) para os IDs e a soma correta da imagem.

## Estabilização final

O HEAD recuperado a87c5f5 integra 88d6062 e a imagem real da tela de login. Foram enviados fa3dfaf (leitura EFI e regressão de SIGPIPE) e 1a9b6a4 (KVM e opção de emulação). A execução de comparação 52177210156 reutiliza a ISO original f641718. As referências a rodadas anteriores abaixo são históricas.

## Situação de 27/12/2026

A candidata f641718 foi recuperada a partir da galeria 8a8970d. O checkpoint e5a6996 integrou KVM6, Install6 e Perf6. A execução 52163127798 reaproveita a mídia nos testes de instalação e resposta gráfica. QA6 confirmou o manifesto Black Glass e a renderização das capturas. Acompanhe os resultados em [TEST-REPORT.md](TEST-REPORT.md).

Confira [a retomada da Alpha 6](ALPHA6-RESUME.md) antes de executar novos testes.

# Alpha 6 · engineering/alpha6-stability

A partir de d4f36ed. Checkpoints b1dabb6, 1cbab63, c20bb14, 4a36df1, 9d80f22, 588722c e bc5fcf6 recuperam integridade visual, desempenho, GRUB, identidade, piloto do Calamares, dispositivos e personalização. Sem alteração de main ou tags.

Conferidos em Debian 13 os quatro testes do ambiente de desenvolvimento, oito do Doctor e dispositivos, testes de desktop e plano APT offline de cada pacote de manutenção do GRUB, isoladamente, sem remoções. Pendente executar a candidata nas quatro combinações Live e instalar em QCOW2. O histórico anterior continua abaixo.

# ZyOS Linux · 1.0.0-alpha.5

A Alpha 5 acrescenta a assinatura CEZBYTE com a logo no menu e na instalação. A Alpha 4 leva o vidro às janelas do sistema. A Alpha 3 acrescenta o Black Glass e um instalador que abre. Veja docs/design/REPORT.md. A Alpha 2 acrescentou o tema CEZBYTE, a logo oficial e correções do instalador, da sessão Live e das atualizações. O estado detalhado e os próximos passos ficam em handoff.md. O histórico abaixo é da Alpha 1.

Ponto de partida 4ad4635 preservado em legacy-core-0.4.3 e legacy/zyos-core-0.4.x. Desenvolvimento em next/linux. O boot e o instalador exigem validação independente dos testes do Core.

Primeira integração em curso. Debian 13, raiz Docker isolada, live-boot, SDDM, Plasma, Qt, Chromium, Calamares, GRUB. Execute make doctor, make iso e make test. Acompanhe os registros e capturas em out/next. Testes em hardware e de instalação completa pendentes.

A revisão 4933764 passou pelos testes Qt no contêiner. A proteção de privacidade interrompeu o build na existência de /root/.ssh. Foi confirmado um diretório vazio. A correção usa rmdir, que falha se houver qualquer arquivo. O modo de instalação usa somente o binário absoluto do Calamares. A imagem local está sendo comprimida após inspeção do initramfs.

Na CI 51023982467 a raiz passou pela proteção de privacidade, mas o boot BIOS parou no GRUB. Após inclusão explícita de biosdisk, o menu apareceu na VM. A imagem local anterior não deve ser distribuída, pois o sqfstar escolheu permissões excessivas para a raiz. Exigimos 0/0 e 0755, verificamos os caches e incluímos testes de entrada por QMP. Em next/linux, uma mensagem de push com o marcador [preview] solicita pré-release após os testes. A main mantém sua automação.
