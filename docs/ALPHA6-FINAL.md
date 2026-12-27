# ZyOS 1.0.0 Alpha 6 · CEZBYTE

Candidata de engenharia x86-64. Os testes valem para a imagem híbrida de [f641718](https://github.com/Zybyte0retr0/ZyOS-Test/commit/f641718). [Baixar o ZIP temporário do Actions](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52158154964/artifacts/17995048265) requer login. Expira em 03/01/2027 às 19h24 UTC. A ISO extraída tem 1.955.690.496 bytes, 10.190.848 a mais que a Alpha 5 (+0,52%). Use a [soma da ISO](evidencias/alpha6/SHA256SUMS.txt) para distinguir as duas imagens Alpha 6 que têm o mesmo nome.

```sh
# Na raiz desta branch, com a ISO extraída na pasta atual
sha256sum -c docs/evidencias/alpha6/SHA256SUMS.txt
git diff --exit-code f641718 HEAD -- VERSION Makefile linux desktop assets boot apps
make theme-check
```

## O que mudou desde a87c5f5

| Frente | Estado | Diagnóstico e resultado |
|---|---|---|
| BIOS e SDDM | TESTADA EM VM | O teste antigo expirou na espera pela sessão Wayland depois da tela de login. As evidências antigas não permitem distinguir perda de tecla, foco ou falha no PAM. O novo controlador comprova a interação antes da senha, ordena os eventos QMP e exige a sessão ativa em seat0, KWin, D-Bus, painel e desbloqueio da mesma sessão. |
| UEFI | TESTADA LOCALMENTE E EM VM | O pipeline curto com grep podia encerrar a leitura prematuramente. O produtor recebeu SIGPIPE e retornou 141 na reprodução local. A nova leitura aguarda o término de efibootmgr e valida a ESP montada, o GUID, a entrada ativa e os carregadores. Isso não demonstra defeito de firmware na ocorrência antiga. |
| KVM | TESTADA EM VM | A permissão individual desapareceu após a sonda, com o mesmo inode. O QEMU do mesmo UID recebeu acesso negado. A autoria da mudança permanece desconhecida. No runner descartável, o grupo kvm foi confirmado antes da execução sem privilégios. |
| ISO e instalação | TESTADA EM VM | Quatro combinações Live de mídia e firmware. Calamares em disco novo, boot independente, autenticação, arquivo persistente, rede, índices APT, reinstalação de GRUB, regeneração de initramfs e retorno de 6.12.121 ao padrão 6.12.122. Zero pacotes atualizáveis nas matrizes curtas. |
| Programas | TESTADA EM VM | Zynsole, ZyScript, Zyrchives e Chromium com janela desenhada e ping em Plasma Wayland via XWayland. Os lançadores usam as implementações KDE existentes e o Chromium com sandbox. |
| Vídeo e widgets | TESTADA EM VM | Vídeo sintético sem áudio com alternância de quadros, encerramento do bloqueador ao desbloquear e restauração do fundo estático. O relógio persistiu entre os boots e foi removido. Seleção manual, DPMS e bateria permanecem pendentes. |
| Black Glass | TESTADA LOCALMENTE | 205 arquivos idênticos à referência e 83 gerados em dia. Há [capturas reais](galeria/1.0.0/alpha6/) de desktop, login, instalador e programas. |
| Teclado e contraste | PARCIAL | Mapa brasileiro com AB11 confirmado em libxkbcommon. O Calamares mostra modelo genérico de 105 teclas. Permanece o baixo contraste das legendas de partição na folha de estilo protegida. |
| Equipamento físico | PENDENTE | Tecla ABNT2 adicional, notebooks, aceleração 3D, suspensão, bateria, dual boot e instalação real permanecem fora das provas em VM. |

## Resultado da candidata

**TESTADA EM VM** · A [rodada prolongada](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52178586568) e a [auditoria](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52181309082) confirmaram 20/20 reinicializações consecutivas em [BIOS](evidencias/alpha6/52178586568-bios.md) e 20/20 em [UEFI](evidencias/alpha6/52178586568-uefi.md). Cada disco teve cinco boots de preparação antes dos ciclos.

A [comparação com a Alpha 5](PERFORMANCE-REPORT.md) confirmou resultados mistos. No Live o menu reabriu em 139 ms contra 275 ms e o Chromium em 592,5 ms contra 602,5 ms. O painel demorou mais 304 ms e a memória aumentou 13 MiB. No disco, o primeiro login aumentou de 5.350 para 5.484 ms. A mediana das três sessões seguintes caiu de 2.630 para 2.605 ms. O desbloqueio subsequente aumentou de 587 para 593 ms. As medições não demonstram ganho geral de desempenho.

**PENDENTE** · A próxima validação é física, começando pelo teclado e pelo modo gráfico do notebook. A Alpha 5 publicada, main, tags, Core legado e Web ficaram preservados. Esta candidata permanece restrita à branch de engenharia e ao artefato de teste.

## Rastreabilidade

O ponto de partida foi a galeria a87c5f5. Os commits fa3dfaf, 59aced1, 1a9b6a4 e 5490c66 corrigiram os três bloqueios do laboratório. O commit 193d447 documentou o mapeamento brasileiro. A matriz curta usou 5490c66 e gerou a galeria 60532d4. A execução prolongada usa ac150f9. O comparativo Live usa a8206b4 e o ensaio de janelas instaladas usa a8628dc, com galeria f9d451c. A auditoria independente entrou em d679a95. A comparação instalada foi adicionada em 8cc42b4 e corrigida em dc2a400. Os relatórios de programas e Live estão em 639bfc3.

A [execução 52177432676](https://github.com/Zybyte0retr0/ZyOS-Test/actions/runs/52177432676) teve sucesso nos dois instaladores e falhou no menu. O comparativo Live subsequente registrou todas as amostras. O resultado verde de 52179430526 foi descartado porque o processo falhou antes de instalar a Alpha 5 e o pipe mascarou o erro. A comparação corrigida exige sucesso dos dois convidados.

- [Testes e ciclos](TEST-REPORT.md) · [Desempenho](PERFORMANCE-REPORT.md) · [Laboratório](INSTALL-QA.md)
- [Compatibilidade](HARDWARE-COMPATIBILITY.md) · [Limites](KNOWN-ISSUES.md) · [Notas](RELEASE-NOTES.md)
- [Continuidade](ALPHA6-RESUME.md) · [Histórico da branch](https://github.com/Zybyte0retr0/ZyOS-Test/commits/engineering/alpha6-stability)
