# Construção da edição Linux

Em amd64 com Debian 13 ou Ubuntu 24.04, Git e Docker funcional, reserve pelo menos 12 GiB livres para o build, mais espaço para testes. O acesso ao daemon Docker equivale a acesso administrativo em instalações rootful. Use um ambiente dedicado.

```sh
sudo apt-get install grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools squashfs-tools qemu-system-x86 ovmf seabios python3 python3-pil
make theme-check
python3 tests/next/test_splash.py
make doctor
make iso
make checksums
make test
make release
```

A raiz nasce de debian:trixie-slim. Os manifestos estão em linux/packages, desktop/packages e apps/packages. O build copia somente as árvores declaradas para uma área isolada. Verifique a árvore antes de distribuir. A raiz não deve conter arquivos pessoais. A saída é out/next. O alvo clean só limpa esta saída. Guarde evidências antes. KVM é preferível, TCG pode exceder o prazo. O comando make release prepara anexos locais após os testes.

## Validação antes de publicar

- Pillow é usado só no computador que testa a ISO. O QEMU salva o primeiro quadro com fundo escuro, símbolo, título e crédito nas regiões esperadas. Uma tela vazia, o console ou uma sessão que abriu sem esse registro não contam como captura do Plymouth.
- O build pede ao APT a fonte correspondente à versão instalada do Calamares. Compila o catálogo completo pt_BR com o Qt da distribuição e verifica os marcadores de substituição. O índice deb-src e a ferramenta de tradução são temporários. O vínculo que ativa a tradução existe só na sessão Live e durante o teste do instalador.
- Pushes em `engenharia/linux-*` executam os testes sem publicar. Inspecione os registros de cada firmware e os PNGs de início e fim. O fluxo do Linux exige KVM em cada um dos quatro cenários.
- A publicação continua restrita a pushes na `main` ou em `next/linux` com o marcador `[preview]`. Use esses caminhos para versões novas somente após aprovação. O job de testes tem acesso de leitura. Nunca mova uma tag existente.
