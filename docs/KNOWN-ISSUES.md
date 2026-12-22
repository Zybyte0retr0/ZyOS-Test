# Limites da prévia

- Não utilizar para instalar em discos pessoais. O ciclo de instalação, login e persistência não foi certificado. Nem a opção de persistência Live nem criptografia devem ser tratadas como backup.
- A conta Live abre sem senha e não recebe sudo geral. Os perfis administrativos e a atualização via sudo destinam-se a uma conta instalada. Atualize os índices APT antes de planejar instalações.
- O ambiente de build não expõe /dev/kvm localmente. A emulação TCG não mede latência, FPS nem desempenho de GPU em hardware real.
- O logotipo oficial não está versionado. O Plymouth usa assinatura textual. A opção de vídeo seguro pode não funcionar em GPUs que requerem KMS.
- Sem assinatura própria, repositório CEZBYTE, inferência ou agentes pré-autenticados. O suporte dos provedores depende de software, licença e conta do usuário.
