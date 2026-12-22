# Construção da edição Linux

Em amd64 com Debian 13 ou Ubuntu 24.04, Git e Docker funcional, reserve pelo menos 12 GiB livres para o build, mais espaço para testes. O acesso ao daemon Docker equivale a acesso administrativo em instalações rootful. Use um ambiente dedicado.

```sh
sudo apt-get install grub-common grub-pc-bin grub-efi-amd64-bin xorriso mtools squashfs-tools qemu-system-x86 ovmf seabios python3
make doctor
make iso
make checksums
make test
make release
```

A raiz nasce de debian:trixie-slim. Os manifestos estão em linux/packages, desktop/packages e apps/packages. O build copia somente as árvores declaradas para uma área isolada. Verifique a árvore antes de distribuir. A raiz não deve conter arquivos pessoais. A saída é out/next. O alvo clean só limpa esta saída. Guarde evidências antes. KVM é preferível, TCG pode exceder o prazo. O comando make release prepara anexos locais após os testes. A publicação automática requer push na main com VERSION inédita, testes aprovados e permissão de escrita limitada ao job publish. Nunca mova uma tag existente.
