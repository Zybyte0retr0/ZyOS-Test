# Manutenção do carregador

O instalador antigo usava os binários do GRUB e pulava a configuração dos pacotes de manutenção que dependia de rede. A Alpha 6 baixa pelo APT do Debian, durante a construção, os dois pacotes correspondentes à versão instalada de grub2-common. Cada instalação tem um só firmware. O Calamares chama linux/calamares/install-grub.py dentro do chroot e configura exclusivamente grub-pc em BIOS ou grub-efi-amd64 em UEFI. Não execute o hook manualmente.

- Em BIOS o destino deve ser o disco único que contém /boot. A seleção persistida usa um link by-id. Sem ID estável, confirme o disco em uma manutenção interativa. Não presuma o nome sda.
- Em UEFI verifique a ESP FAT com `findmnt /boot/efi`, a entrada ZyOS com `sudo efibootmgr -v` e o arquivo EFI/ZyOS/grubx64.efi. O instalador preserva uma cópia de contingência preexistente e recusa sobrescrever um diretório EFI/ZyOS já existente. A cópia EFI/BOOT é de primeiro arranque e pode divergir após atualizações.
- No instalado use `zyos doctor --boot`, `sudo dpkg --audit`, `ls -lh /boot` e `sudo grub-script-check /boot/grub/grub.cfg`. O simples êxito do APT não comprova a atualização do setor de boot ou da entrada EFI. Verifique os avisos e o próximo boot pelo disco.

Para recuperação, primeiro preserve os dados e o kernel funcional. O menu avançado do GRUB permite selecionar outro kernel instalado. Confira o espaço em /boot e na ESP antes de reparar pacotes. Use `sudo update-initramfs -u -k all` e `sudo update-grub` somente com as montagens confirmadas. Para máquinas que já usavam a Alpha 5, confirme firmware, backups e partições antes de qualquer manutenção do bootloader. Não há migração automática para sistemas existentes. Particionamento manual, dual boot e Secure Boot exigem testes separados.
