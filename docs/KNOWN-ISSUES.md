# Limites da prévia

- Não utilizar para instalar em discos pessoais. O ciclo de instalação, login e persistência não foi certificado. Nem a opção de persistência Live nem criptografia devem ser tratadas como backup.
- A conta Live abre sem senha e não recebe sudo geral. Os perfis administrativos e a atualização via sudo destinam-se a uma conta instalada. Atualize os índices APT antes de planejar instalações.
- O ambiente de build não expõe /dev/kvm localmente. A emulação TCG não mede latência, FPS nem desempenho de GPU em hardware real.
- A Alpha 1 publicada tem duas falhas corrigidas nesta linha: o instalador aborta na etapa de pacotes, com o disco já particionado, e a sessão Live bloqueia a tela após 5 minutos, sem senha que a desbloqueie.
- O sistema instalado fica sem os pacotes grub-pc ou grub-efi-amd64, só com os binários. Atualizações do GRUB não são regravadas no disco. A correção depende de um teste de instalação real.
- O ícone Instalar ZyOS pode não aparecer na área de trabalho Live, por concorrência do script da Debian com o início da sessão. O atalho do menu está sempre presente.
- Os firmwares NVIDIA, Broadcom e de áudio Intel SOF acompanham a imagem, sem teste em hardware físico.
- A opção de vídeo seguro pode não funcionar em GPUs que requerem KMS.
- Sem assinatura própria, repositório CEZBYTE, inferência ou agentes pré-autenticados. O suporte dos provedores depende de software, licença e conta do usuário.
