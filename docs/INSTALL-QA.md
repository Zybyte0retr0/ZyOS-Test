# Instalação da Alpha 6 em disco descartável

O laboratório executa o Calamares da imagem em uma VM x86-64 com KVM, Q35,
2 vCPUs, 4 GiB, vídeo VirtIO e um QCOW2 novo de 32 GiB. Cada execução usa um
único firmware, SeaBIOS ou OVMF sem Secure Boot. A instalação é automática,
sem rede, em disco vazio. A atualização posterior usa rede de usuário do QEMU
e os repositórios configurados na instalação.

## Reprodução

Na raiz do repositório, use uma máquina com acesso de leitura e escrita a
`/dev/kvm`. Instale `gcc g++ libx11-dev pkg-config qt6-base-dev cpio gzip python3 qemu-utils
qemu-system-x86 seabios ovmf xorriso`. Reserve espaço para a ISO, a cópia
temporária do initramfs e o crescimento do QCOW2.

Prepare em `out/next` uma única ISO cuja soma foi conferida no manifesto da
mesma compilação. Caso o build já tenha gerado `tree/live` junto com essa
imagem, dispense a extração.

```bash
mkdir -p out/next/tree/live
xorriso -osirrox on -indev out/next/*.iso \
    -extract /live/vmlinuz out/next/tree/live/vmlinuz \
    -extract /live/initrd.img out/next/tree/live/initrd.img
python3 tests/install/test_runner.py
bash tests/install/run bios
bash tests/install/run uefi
```

Para o ensaio de resistência, use `ZYOS_REBOOTS=20 bash tests/install/run uefi`
ou escolha `bios`. A sequência curta contém um ciclo extra para os widgets. A longa faz 20 ciclos extras no total, incluindo o dos widgets.
O workflow ZyOS Linux permite repetir uma ISO compatível da mesma branch
por meio de `reuse`. Guarde o identificador da execução de origem e o da
repetição para distinguir a versão da imagem e a versão dos testes.

## Critérios e evidências

| Etapa | Evidência exigida |
| --- | --- |
| Live | O kernel da ISO recebe um initramfs adicional de teste. O agente verifica o DMI, a identificação de `vda`, o tamanho, a ausência de assinaturas e a inexistência de outros discos. |
| Calamares | O piloto Qt interage com os widgets reais em modo offscreen. Confere teclado brasileiro, resumo pt_BR, fuso de São Paulo e conclusão. As imagens permitidas são `welcome`, `keyboard`, `partition`, `summary` e `finished`. |
| Primeiro boot | A outra invocação do QEMU contém somente o disco, sem CD, kernel ou initramfs externos. A NVRAM do OVMF é preservada. O laboratório acrescenta um getty serial e o script de verificação ao disco, sem editar o GRUB. |
| Autenticação | O usuário criado pelo instalador entra pelo getty. Uma tentativa incorreta de `sudo -v` deve falhar. A correta deve permitir `sudo whoami` e `sudo -i id -u`. O teste exige root bloqueado e recusa de `su -` com a senha do usuário. |
| Contas de teste | Uma conta comum deve ter o acesso administrativo negado. Só nessa VM o teste define uma senha de root independente para confirmar `su -`, elimina essa senha e confirma o bloqueio novamente. |
| Reinício e manutenção | O arquivo de prova deve persistir. O teste exige rede, índices APT completos, atualização sem remoções, reinstalação dos pacotes de manutenção, regeneração de initramfs e GRUB e verificação do dpkg. |
| Kernels | Se houver outra versão disponível, `grub-reboot` seleciona primeiro essa versão e depois a original. Cada uma é conferida com `uname -r`. O marcador `no-alternate-available` indica que a troca de kernel ficou sem validação. |
| Sessão | No boot padrão depois da manutenção, o teste exige a tela do SDDM, autentica pelo teclado virtual e consulta o painel do Plasma via D-Bus na sessão Wayland. Captura `login.png` antes da digitação e `desktop.png` após a resposta. Bloqueia e desbloqueia a mesma sessão, conferindo a continuidade do processo Plasma. |
| Resistência | Cada boot deve apresentar identificador inédito, autenticação funcional, disco independente e arquivo persistente. |

O resultado de cada firmware fica em `out/next/install-bios/` ou
`out/next/install-uefi/`. Exija saída zero e `ZYOS_INSTALL_PASS` com o firmware
correto em `result.log`. Uma captura isolada ou os testes unitários do protocolo
não comprovam a instalação. Os tempos dos marcadores incluem esperas do
laboratório e não servem como benchmark de inicialização ou desbloqueio.

O arquivo bruto da serial, a página de senhas, o log interno do Calamares,
a NVRAM, as credenciais e o disco ficam fora dos artefatos. O diretório
temporário é privado e descartado ao encerrar o script. Não execute
`guest` ou `installed` no host.

## Limites

O teste de mídia original por CD e USB é separado e usa `tests/next/boot.py`.
A disposição brasileira é verificada na configuração do sistema. A digitação
virtual de caracteres especiais usa teclas comuns aos layouts brasileiro e
americano. A certificação de um teclado ABNT2 físico, o particionamento manual,
a suspensão, a instalação com outros sistemas presentes e a compatibilidade
de hardware requerem ensaios específicos.

### Personalização nas sequências curta e longa

O primeiro ciclo extra verifica o widget persistido. No login anterior, a conta descartável importou um vídeo sintético mudo com duas cores e adicionou um relógio pelo Plasma. No bloqueio o QMP precisa observar pelo menos duas alternâncias das cores antes da digitação. O teste restaura a configuração, confere o fim do processo do bloqueador e, após reiniciar, confere e remove o relógio. A seleção por diálogo, posicionamento, bateria e suspensão são verificações independentes. As duas sequências verificam também o bloqueio estático em cada sessão gráfica. Depois do vídeo, o piloto abre Zynsole, ZyScript, Zyrchives e Chromium pelo gerenciador systemd do usuário. Cada janela precisa estar visível, desenhada e responder a um ping EWMH do próprio processo. Os programas usam XWayland no Plasma Wayland. O perfil do navegador é temporário e o sandbox continua ativo.

O tempo de login vai do envio do Enter à resposta do painel. O tempo de desbloqueio termina quando a sessão anterior volta a responder ao teste, com amostragem de 100 ms do estado do bloqueio. O QMP só recebe quadros de uma conta de laboratório. Os quadros de cor ficam no diretório privado e são apagados antes de enviar qualquer tecla. O arquivo keys.json contém somente o nome Qt do plugin. A credencial aleatória nasce dentro do diretório temporário 0700. Nunca arquive o diretório, o disco nem o log interno do instalador.

## Seleção do acelerador e repetição seletiva

Antes de iniciar cada máquina, tests/accelerator.py registra a identidade e namespaces do processo, modo, UID, GID, inode, ctime e ACL do dispositivo. A sonda abre /dev/kvm em leitura e escrita, verifica a API 12, cria e fecha uma VM sem vCPUs e confirma query-kvm em um QEMU pausado. Uma segunda abertura depois do encerramento da sonda verifica o acesso no momento de iniciar a carga real. No runner efêmero do GitHub, tests/with-kvm-group associa a conta runner ao grupo do dispositivo e confirma o UID e o GID antes de executar os testes. O modo do dispositivo permanece intacto. Somente um PermissionError combinado com falta de acesso efetivo no Actions aciona a correção de ACL para o UID do executor. O processo do laboratório e as VMs continuam sem privilégios.

Os modos funcionais podem usar TCG com CPU max e prazos ampliados. O teste de desempenho encerra com bloqueio se alguma partida não puder usar KVM. O tempo de uma sonda fica fora da medição de boot. Use o SHA da imagem e a opção de suíte para distinguir alterações do sistema das alterações de teste.

```sh
python3 tests/test_accelerator.py
python3 tests/install/test_runner.py
bash tests/install/test_ram
bash tests/test_gallery
gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=install
gh workflow run linux.yml --ref engineering/alpha6-stability -f reuse=52158154964 -f suite=response
```

O fluxo exige que a construção Live de origem tenha sido aprovada, que o artefato esteja disponível e que a árvore que entra na ISO seja a mesma. A instalação e a medição verificam os hashes após baixar o artefato. Os testes com 20 ciclos exigem aprovação prévia da instalação curta em ambos os firmwares.

### Auditoria independente

Após concluir as duas instalações, use `gh workflow run linux.yml --ref engineering/alpha6-stability -f audit=ID`, acrescentando `-f cycles=20` para o ensaio prolongado. Não forneça reuse. O job tem acesso de leitura, não executa arquivos do artefato e não inicia novas VMs. Espera a sequência completa com kernel anterior. Valida marcadores, ordem, identidade de cada boot, firmware, acelerador, login, serviços, persistência e saída dos dois laboratórios. Publica o SHA-256 dos logs nas anotações do job.
