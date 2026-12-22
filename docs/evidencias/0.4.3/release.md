### Desempenho em máquina virtual

| Medição | 0.4.2 | 0.4.3 |
|---|---:|---:|
| ISO | 400 KiB | 504 KiB |
| RAM mínima observada em BIOS | 5 MiB | 5 MiB |
| RAM mínima observada em UEFI | 48 MiB | 48 MiB |
| Boot por CD em BIOS com 8 MiB | 482 ms | 469 ms |
| Boot por CD em UEFI com 64 MiB | 4,799 s | 4,190 s |

Medições locais no QEMU 10.0.13 com TCG, SeaBIOS e OVMF. Mediana de sete partidas a frio alternadas por versão, do início do processo até o desktop, incluindo o firmware. Os tempos variam com a carga do hospedeiro. Os mínimos de RAM indicam boot e desligamento em CD virtual sem disco de dados. Para trabalhar no kit, use 64 MiB.

Os 104 KiB adicionais permitem que o SeaBIOS reconheça um cilindro completo ao inicializar a imagem como disco USB. O volume FAT12 serve como partição EFI e imagem El Torito. O kernel continua sem driver USB próprio. A ISO avulsa abre uma sessão temporária.

[Resultados locais e estrutura da imagem](https://github.com/Zybyte0retr0/ZyOS-Test/tree/v0.4.3/docs/evidencias/0.4.3) · [Guia de uso](https://github.com/Zybyte0retr0/ZyOS-Test/blob/v0.4.3/BUILD.md) · [Galeria da interface 0.4.2](https://github.com/Zybyte0retr0/ZyOS-Test/tree/v0.4.2/docs/galeria/0.4.2)

Para conferir os arquivos publicados, use o SHA256SUMS.txt da Release. O ambiente de compilação do GitHub pode produzir hashes diferentes dos locais.
