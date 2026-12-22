# Rufus

Use a ISO inteira verificada. Faça backup do pendrive, confira modelo e tamanho e selecione a ISO. A gravação apaga o pendrive. Se houver escolha, use Imagem DD para preservar MBR, GPT e ESP. A cópia em modo ISO recria o sistema de arquivos, pode alterar o GRUB e perde a geometria híbrida. FAT32 limita cada arquivo a menos de 4 GiB. A presença de EFI/BOOT/BOOTX64.EFI é necessária mas insuficiente para garantir esse modo. Rufus, Etcher, Ventoy, Secure Boot e mídias físicas aguardam testes individuais.
