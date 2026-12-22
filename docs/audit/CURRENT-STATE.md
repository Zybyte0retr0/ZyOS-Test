# Auditoria do ponto de partida

Em 22/12/2026, main e v0.4.3 apontavam a 4ad4635. O PR 1 integrou a linha 0.4.2 e não havia issues listadas. Havia duas prévias, 0.4.2 e 0.4.3. A branch de engenharia anterior permanece no GitHub. Não havia AGENTS.md no checkout.

O Makefile do Core chama NASM, GCC, mtools, xorriso e Python. O MBR próprio carrega a imagem El Torito e a ESP FAT12 compartilha o PE EFI com a árvore ISO. Os testes de 0.4.3 registram boot em BIOS e UEFI por USB virtual e CD, ZyFS em disco IDE virtual, teclado e mouse PS/2 e ferramentas nativas. Essas evidências históricas não validam Linux.

O Core desenha em framebuffer de CPU, usa fontes e ícones gerados, memória sem isolamento entre aplicações, multitarefa cooperativa e um subconjunto de PE. O terminal executa comandos próprios. HTTP numérico e HTML parcial não oferecem navegação Web moderna. O HTML autônomo é uma simulação separada com IndexedDB. A ISO e o ZIP de distribuicao/0.4.2 são históricos. A licença do código próprio continua sem concessão explícita.
