# Limites da prévia

## Alpha 7

- O desktop e o bloqueio têm configurações independentes. A continuidade usa o quadro escolhido na mídia. Não há envio do último quadro da sessão, relógio duplicado ou alteração de PAM. Os controles visíveis são os disponibilizados pelo tema de bloqueio do Plasma.
- O fluxo de conversão requer namespaces de usuário e Bubblewrap. WebP animado, áudio, reprodução reversa e fontes remotas não estão disponíveis.
- Qualidade 4K pode consumir muita CPU e memória. Em software, quadros intermediários podem ser descartados. Para Ivy Bridge, comece pelo perfil Econômico. Validação física, suspensão, DPMS e autonomia pendentes.
- O instalador tem uma regra local de legibilidade. Os arquivos protegidos da identidade permanecem inalterados.

## Observações anteriores

- Não utilizar para instalar em discos pessoais. A instalação foi concluída em discos virtuais BIOS e UEFI, com login, sudo e reinício, mas não em máquina física. Particionamento manual, criptografia e dual boot não foram testados. Nem a persistência Live nem a criptografia devem ser tratadas como backup.
- A conta Live abre sem senha e não recebe sudo geral. Os perfis administrativos e a atualização via sudo destinam-se a uma conta instalada. Atualize os índices APT antes de planejar instalações.
- O ambiente de build não expõe /dev/kvm localmente. A emulação TCG não mede latência, FPS nem desempenho de GPU em hardware real.
- **O instalador não abre nas Alphas 1 e 2 publicadas.** A chave `slideshow` foi removida da configuração do Calamares, que encerra com `key not found: slideshow` antes da primeira tela. Corrigido na Alpha 3. A afirmação anterior, de que ele abortava com o disco já particionado, estava errada: ele não chega a essa etapa.
- Outros dois defeitos corrigidos nesta linha só apareceriam depois: toda senha era recusada, por falta do dicionário `cracklib-runtime`, e o fuso padrão era Nova York.
- A sessão Live da Alpha 1 bloqueia a tela após 5 minutos, sem senha que a desbloqueie. Corrigido na Alpha 2.
- Nas imagens anteriores à Alpha 6, o sistema instalado fica sem os pacotes grub-pc ou grub-efi-amd64, só com os binários. Atualizações do GRUB não são regravadas no disco. Confirmado nas duas instalações de teste, que iniciam normalmente. Nesta revisão, `zyos doctor` alerta se não conseguir confirmar o pacote do modo de boot atual. O diagnóstico não reinstala o carregador.
- Os firmwares NVIDIA, Broadcom e de áudio Intel SOF acompanham a imagem, sem teste em hardware físico.
- A opção de vídeo seguro pode não funcionar em GPUs que requerem KMS.
- As ISOs não têm assinatura digital; a conferência é pela soma SHA-256. Sem repositório CEZBYTE, inferência ou agentes pré-autenticados. O suporte dos provedores depende de software, licença e conta do usuário.
- Na Alpha 5 publicada, o resumo do instalador em português mostra "Configure timezone para 1" e "modelo teclado foi configurado para 1". As escolhas são aplicadas. A correção nesta branch restaura a substituição de %1 nos dois textos. As capturas da Alpha 6 em [BIOS](galeria/1.0.0/alpha6/bios-summary.png) e [UEFI](galeria/1.0.0/alpha6/uefi-summary.png) confirmam o fuso de São Paulo, o modelo e o layout com o texto preenchido.

## Candidata f641718

- No resumo do particionamento do Calamares, há legendas de partição com baixo contraste. A folha de estilo linux/calamares/stylesheet.qss está protegida na linha 205 de tests/next/black-glass.sha256. A ressalva continua aberta. O layout brasileiro foi selecionado com modelo genérico de 105 teclas na VM. A tecla física específica do ABNT2 ainda precisa de validação.
- Os títulos internos e créditos dos aplicativos podem continuar mostrando nomes KDE. Os novos nomes aparecem nos lançadores.
- A máquina do laboratório usa vídeo VirtIO e 4 GiB. O desempenho dos notebooks físicos e a suspensão em bateria permanecem sem medição. O bloqueio do Live é desabilitado pela política da conta temporária. Ensaios de desbloqueio com senha exigem a VM instalada.
