# Relatório de validação · ZyOS Linux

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
