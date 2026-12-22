# Arquitetura

[Decisão de base](architecture/decisions/001-debian.md). O GRUB standalone em i386-pc e x86_64-efi localiza /live/zyos.id. O catálogo El Torito, MBR GRUB e GPT com ESP atendem CD e disco. O initramfs localiza live/filesystem.squashfs. O Live usa uma camada gravável temporária. SDDM inicia o usuário zyos no Plasma Wayland, com XWayland para compatibilidade. O modo seguro escolhe Plasma X11 e software. A tela não tem geometria fixa.

NetworkManager controla interfaces, PipeWire e WirePlumber fazem a sessão de áudio, Mesa oferece aceleração conforme suporte. Aplicativos Qt e CLI consultam o sistema e delegam ao APT por sudo mediante ação explícita. Calamares usa Polkit para a sessão local e recebe o SquashFS original, sem conta ou autologin criados em tempo de execução. Não há repositório próprio ativo nem serviço de IA obrigatório.
