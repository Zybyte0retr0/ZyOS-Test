# Diagnóstico

- Se a imagem não iniciar, verifique o manifesto e a mídia completa. Teste primeiro a ISO em VM. Escolha o modo de log no GRUB para ler mensagens.
- Sem vídeo, consulte RECOVERY.md. Sem entrada, teste outra porta USB e verifique lsusb e os eventos de libinput.
- Sem rede, verifique nmcli general, nmcli device, rfkill, ip route, getent hosts deb.debian.org e data do sistema. Não contorne a verificação TLS.
- Para falhas de instalação ou atualização, preserve logs do Calamares, saída de dpkg --audit e zyos doctor, removendo dados pessoais antes de compartilhar.
