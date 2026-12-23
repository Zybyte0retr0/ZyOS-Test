# Relatório de validação · ZyOS Linux

Ambiente de construção Debian 13 em Docker. Testes de interface em Qt offscreen cobrem duas janelas de preferências, o Developer Center, detecção de projeto, CLI e rejeição de parâmetros inválidos. O build verifica pacotes, tema no initramfs, assinatura do catálogo e referências BIOS/UEFI. O teste do navegador não usa credenciais.

A matriz automatizada usa QEMU q35, 2 vCPUs, 4096 MiB, VGA VirtIO, SeaBIOS ou OVMF, CD ou dispositivo xHCI usb-storage. O perfil DMI ZyOS-QA executa uma rotina como usuário comum dentro do Konsole e envia os resultados pela porta serial. O critério final requer compilação de C e C++, ambiente virtual Python, Node, clone Git local, HTTP em loopback e Chromium headless interpretando JavaScript. O teste observa o processo Dolphin e captura o vídeo. Não certifica a interação completa com cada aplicação.

Antes do resultado final, a rotina também confere o esquema e o tema Plasma CEZBYTE, um único painel, o perfil visual Performance, os cinco componentes da barra, os ícones CEZBYTE, a ausência de erros de QML nos plasmoides próprios, a versão informada por `zyos --version` e que um pedido de bloqueio não bloqueia a sessão Live. O build simula a remoção de pacotes feita pelo instalador. Isso não equivale a uma instalação.

O fluxo só prepara anexos após os quatro cenários. O estado de cada execução fica em Actions. A confirmação da interface exige inspeção das capturas. Instalação em disco, uso posterior, internet externa, monitores e equipamentos físicos precisam de validação separada. Não há metas de FPS ou RAM dadas como atingidas.
